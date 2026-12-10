import hashlib
import json
from datetime import UTC, datetime
from time import perf_counter
from uuid import uuid4

from openai import OpenAIError
from openai.types.responses import Response

from knowledge_copilot.generation.controls import (
    generation_cost_usd,
    generation_upper_bound_usd,
)
from knowledge_copilot.generation.token_counting import count_request_input_tokens
from knowledge_copilot.retrieval.api_usage import (
    append_usage_record,
    ensure_budget,
    mark_usage_call_started,
    read_budget_total_usd,
)
from knowledge_copilot.utils.validations import (
    validate_int_notboolean_positive,
    validate_nonempty_string,
)


class GenerationRequestError(RuntimeError):
    pass


MODEL = "gpt-6-luna"


def request_generation_once(
    client,
    messages,
    text_format,
    usage_path,
    *,
    max_output_tokens=2048,
    max_input_tokens=None,
    final_evaluation=False,
    cache_generation_prompt: bool = True,
) -> Response:
    """Check the budget, generate once, and record usage before returning.

    Args:
        client: OpenAI client configured with max_retries=0.
        messages: Prepared input messages, including instructions and source data.
        text_format: Structured output format dictionary containing a non-empty
            string name.
        usage_path: Path to the JSONL usage ledger shared with embeddings.
        max_output_tokens: Positive integer output limit, excluding booleans,
            up to 128,000. Defaults to 2,048.
        max_input_tokens: Optional positive integer limit, excluding booleans,
            for the counted input tokens. When provided, the counted input
            tokens must not exceed it, otherwise ValueError is raised before
            any generation request. Defaults to None, which preserves the
            existing input checks.
        final_evaluation: Whether the budget check may use the final evaluation
            reserve. Must be a boolean.
        cache_generation_prompt: When True (default), omits explicit prompt
            cache options so evaluation flows keep their default caching
            behavior. When False, sets ``prompt_cache_options={"mode": "explicit"}``
            to disable implicit prompt caching.

    Returns:
        The original SDK Response with status completed and valid usage, after
        its cost is recorded. Output JSON and citations are not validated here.

    Raises:
        ValueError: Configuration, counting input, or pricing limits are invalid.
            It is also raised when the counted input tokens exceed
            max_input_tokens.
        GenerationRequestError: Generation raises OpenAIError, reports invalid
            or missing usage, or returns a status other than completed.

    Reads the ledger and counts the full input before checking a one-attempt
    cost bound. Preflight failures propagate without generation or a generation
    record. After generation, valid usage determines the recorded cost; provider
    errors and invalid usage instead record the preflight upper bound as
    unconfirmed consumption. Ledger errors propagate and prevent a response
    from being returned, taking precedence over generation errors.
    """

    # Validate parameters
    # ---------------------------------------------
    if client.max_retries != 0:
        raise ValueError(
            "client.max_retries must be 0 so each generation request makes exactly one attempt"
        )

    validate_int_notboolean_positive(
        max_output_tokens, "max_output_tokens must be a positive integer, not a boolean"
    )
    if max_output_tokens > 128_000:
        raise ValueError("max_output_tokens must not exceed 128,000")

    if max_input_tokens is not None:
        validate_int_notboolean_positive(
            max_input_tokens,
            "max_input_tokens must be a positive integer, not a boolean",
        )

    if not isinstance(final_evaluation, bool):
        raise ValueError("final_evaluation must be a boolean")  # noqa: TRY004

    if not isinstance(cache_generation_prompt, bool):
        raise ValueError("cache_generation_prompt must be a boolean")  # noqa: TRY004

    if not isinstance(text_format, dict) or "name" not in text_format:
        raise ValueError("text_format must be a dictionary containing a 'name' key")
    validate_nonempty_string(
        text_format["name"], "text_format['name'] must be a non-empty string"
    )

    # Check Budget
    # ---------------------------------------------
    spent = read_budget_total_usd(usage_path)
    counted_input_tokens = count_request_input_tokens(
        client, input_data=messages, text_format=text_format
    )
    if max_input_tokens is not None and counted_input_tokens > max_input_tokens:
        raise ValueError(
            f"counted input tokens ({counted_input_tokens}) exceed "
            f"max_input_tokens ({max_input_tokens})"
        )
    upper_bound_usd = generation_upper_bound_usd(
        max_input_tokens=counted_input_tokens,
        max_output_tokens=max_output_tokens,
        attempts=1,
    )
    ensure_budget(
        spent_usd=spent,
        estimated_usd=upper_bound_usd,
        final_evaluation=final_evaluation,
    )

    # Submit a LLM request
    # ---------------------------------------------
    request_parameters = {
        "model": MODEL,
        "input": messages,
        "reasoning": {"effort": "none"},
        "text": {"format": text_format},
        "max_output_tokens": max_output_tokens,
        "truncation": "disabled",
        "store": False,
        "service_tier": "default",
        "timeout": 30.0,
    }
    if not cache_generation_prompt:
        request_parameters["prompt_cache_options"] = {"mode": "explicit"}

    response = None
    provider_error = None
    request_started = perf_counter()
    try:
        # Record that a provider API has started
        mark_usage_call_started()

        response = client.responses.create(**request_parameters)
    except OpenAIError as error:
        provider_error = error
    response_duration = (perf_counter() - request_started) * 1000

    # Usage and registration
    # ---------------------------------------------
    usage_error = None
    status = "provider_error"
    cost_basis = "upper_bound"
    generation_cost = upper_bound_usd
    input_tokens = None
    output_tokens = None
    cached_read_tokens = None
    cache_write_tokens = None

    if provider_error is None:
        status = response.status
        cost_basis = "provider_tokens"

        try:
            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens
            cached_read_tokens = response.usage.input_tokens_details.cached_tokens
            cache_write_tokens = response.usage.input_tokens_details.cache_write_tokens

            # the tokens are validated within generation_cost_usd
            generation_cost = generation_cost_usd(
                input_tokens,
                output_tokens,
                cached_input_tokens=cached_read_tokens,
                cache_write_tokens=cache_write_tokens,
            )

        except (AttributeError, ValueError) as error:
            usage_error = error
            status = "invalid_usage"
            cost_basis = "upper_bound"
            generation_cost = upper_bound_usd
            input_tokens = None
            output_tokens = None
            cached_read_tokens = None
            cache_write_tokens = None

    # request_sha256 calculation
    request_json = json.dumps(
        request_parameters, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    request_sha256 = hashlib.sha256(request_json).hexdigest()

    usage_record = {
        "schema_version": "api-usage.v1",
        "operation": "generation",
        "call_id": str(uuid4()),
        "model": MODEL,
        "response_model": response.model if response is not None else None,
        # Result
        "status": status,
        "cost_basis": cost_basis,
        "cost_usd": str(generation_cost),
        # Token Counters
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cached_input_tokens": cached_read_tokens,
        "cache_write_tokens": cache_write_tokens,
        # Configuration
        "counted_input_tokens": counted_input_tokens,
        "max_output_tokens": max_output_tokens,
        "reasoning_effort": "none",
        "service_tier": "default",
        "answer_format_name": text_format["name"],
        # Traceability
        "response_id": response.id if response is not None else None,
        "provider_request_id": (
            response._request_id
            if response is not None
            else getattr(provider_error, "request_id", None)
        ),
        "request_sha256": request_sha256,
        "created_at": datetime.now(UTC).isoformat(),
        "generation_latency_ms": response_duration,
        # Prices
        "price_checked_on": "2026-10-17",
        "price_source": "https://developers.openai.com/api/docs/pricing",
    }

    append_usage_record(path=usage_path, record=usage_record)

    if provider_error is not None:
        raise GenerationRequestError(
            "Generation provider request failed"
        ) from provider_error

    if usage_error is not None:
        raise GenerationRequestError(
            "Generation response usage is missing or invalid"
        ) from usage_error

    if response.status == "completed":
        return response

    raise GenerationRequestError(
        f"Generation request did not complete (status={response.status!r})"
    )
