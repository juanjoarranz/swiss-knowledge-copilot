"""Offline single-attempt generation and accounting contract for Build 11.

The injected client never reaches the network. Returning an SDK response here
does not validate its answer JSON or citations; that is a subsequent boundary.
"""

import json
from copy import deepcopy
from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from openai import OpenAIError

from knowledge_copilot.generation.prompt import answer_text_format
from knowledge_copilot.generation.provider import (
    GenerationRequestError,
    request_generation_once,
)
from knowledge_copilot.retrieval.api_usage import (
    append_usage_record,
    read_budget_total_usd,
)


@pytest.fixture
def messages():
    return [
        {"role": "developer", "content": "Use only supplied passages."},
        {"role": "user", "content": '{"question":"What is supported?","passages":[]}'},
    ]


@pytest.fixture
def response():
    return SimpleNamespace(
        id="resp-synthetic",
        _request_id="req-synthetic",
        model="gpt-6-luna",
        status="completed",
        output_text="{}",
        usage=SimpleNamespace(
            input_tokens=1000,
            output_tokens=100,
            input_tokens_details=SimpleNamespace(
                cached_tokens=400, cache_write_tokens=200
            ),
            output_tokens_details=SimpleNamespace(reasoning_tokens=0),
        ),
    )


@pytest.fixture
def client(response):
    return SimpleNamespace(
        max_retries=0,
        responses=SimpleNamespace(
            input_tokens=SimpleNamespace(
                count=Mock(
                    return_value=SimpleNamespace(
                        object="response.input_tokens",
                        input_tokens=1000,
                    )
                ),
            ),
            create=Mock(return_value=response),
        ),
    )


def records(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def seed_spending(path, amount):
    append_usage_record(
        path,
        {
            "schema_version": "api-usage.v1",
            "call_id": "earlier-embedding-call",
            "operation": "embedding",
            "model": "text-embedding-3-small",
            "cost_usd": amount,
            "cost_basis": "provider_tokens",
        },
    )


def test_request_error_is_an_operational_error():
    assert issubclass(GenerationRequestError, RuntimeError)


def test_sends_one_fixed_configuration_and_returns_the_sdk_response(
    client,
    response,
    messages,
    tmp_path,
):
    text_format = answer_text_format()
    result = request_generation_once(
        client, messages, text_format, tmp_path / "usage.jsonl"
    )

    assert result is response
    client.responses.input_tokens.count.assert_called_once_with(
        model="gpt-6-luna",
        input=messages,
        reasoning={"effort": "none"},
        truncation="disabled",
        text={"format": text_format},
    )
    client.responses.create.assert_called_once_with(
        model="gpt-6-luna",
        input=messages,
        reasoning={"effort": "none"},
        text={"format": text_format},
        max_output_tokens=2048,
        truncation="disabled",
        store=False,
        service_tier="default",
        timeout=30.0,
    )


def test_records_observed_cost_and_trace_metadata(client, messages, tmp_path):
    ledger = tmp_path / "usage.jsonl"
    request_generation_once(client, messages, answer_text_format(), ledger)

    [record] = records(ledger)
    assert record["schema_version"] == "api-usage.v1"
    assert record["operation"] == "generation"
    assert record["model"] == "gpt-6-luna"
    assert record["response_model"] == "gpt-6-luna"
    assert record["response_id"] == "resp-synthetic"
    assert record["provider_request_id"] == "req-synthetic"
    assert record["status"] == "completed"
    assert record["cost_basis"] == "provider_tokens"
    assert isinstance(record["cost_usd"], str)
    assert Decimal(record["cost_usd"]) == Decimal("0.000119")
    assert read_budget_total_usd(ledger) == Decimal("0.000119")
    assert record["input_tokens"] == 1000
    assert record["output_tokens"] == 100
    assert record["cached_input_tokens"] == 400
    assert record["cache_write_tokens"] == 200
    assert record["counted_input_tokens"] == 1000
    assert record["max_output_tokens"] == 2048
    assert record["reasoning_effort"] == "none"
    assert record["service_tier"] == "default"
    assert record["answer_format_name"] == "auditable_answer_v1"
    assert record["price_checked_on"] == "2026-10-17"
    assert record["price_source"] == "https://developers.openai.com/api/docs/pricing"
    assert isinstance(record["call_id"], str) and record["call_id"].strip()
    assert len(record["request_sha256"]) == 64
    assert int(record["request_sha256"], 16) >= 0
    assert datetime.fromisoformat(record["created_at"]).utcoffset().total_seconds() == 0
    assert record["generation_latency_ms"] >= 0


def test_reasoning_tokens_are_not_added_to_output_tokens_again(
    client,
    response,
    messages,
    tmp_path,
):
    response.usage.output_tokens_details.reasoning_tokens = 20
    ledger = tmp_path / "usage.jsonl"
    request_generation_once(client, messages, answer_text_format(), ledger)
    assert read_budget_total_usd(ledger) == Decimal("0.000119")


def test_identical_requests_have_stable_fingerprints_and_distinct_call_ids(
    client,
    messages,
    tmp_path,
):
    ledger = tmp_path / "usage.jsonl"
    request_generation_once(client, messages, answer_text_format(), ledger)
    request_generation_once(client, messages, answer_text_format(), ledger)
    first, second = records(ledger)
    assert first["request_sha256"] == second["request_sha256"]
    assert first["call_id"] != second["call_id"]
    assert read_budget_total_usd(ledger) == Decimal("0.000238")


def test_changed_request_settings_change_the_fingerprint(client, messages, tmp_path):
    ledger = tmp_path / "usage.jsonl"
    request_generation_once(client, messages, answer_text_format(), ledger)
    request_generation_once(
        client,
        messages,
        answer_text_format(),
        ledger,
        max_output_tokens=500,
    )
    first, second = records(ledger)
    assert first["request_sha256"] != second["request_sha256"]


def test_budget_guard_runs_before_generation_and_preserves_existing_ledger(
    client,
    messages,
    tmp_path,
):
    ledger = tmp_path / "usage.jsonl"
    seed_spending(ledger, "30")
    before = ledger.read_bytes()
    with pytest.warns(UserWarning), pytest.raises(RuntimeError):
        request_generation_once(client, messages, answer_text_format(), ledger)
    client.responses.create.assert_not_called()
    assert ledger.read_bytes() == before


def test_final_evaluation_flag_can_use_the_existing_reserve(client, messages, tmp_path):
    ledger = tmp_path / "usage.jsonl"
    seed_spending(ledger, "30")
    with pytest.warns(UserWarning):
        request_generation_once(
            client,
            messages,
            answer_text_format(),
            ledger,
            final_evaluation=True,
        )
    assert read_budget_total_usd(ledger) == Decimal("30.000119")


def test_corrupt_ledger_stops_before_any_provider_access(client, messages, tmp_path):
    ledger = tmp_path / "usage.jsonl"
    ledger.write_text("not json\n", encoding="utf-8")
    with pytest.raises(ValueError):
        request_generation_once(client, messages, answer_text_format(), ledger)
    client.responses.input_tokens.count.assert_not_called()
    client.responses.create.assert_not_called()


def test_counting_failure_does_not_start_generation_or_create_a_usage_record(
    client,
    messages,
    tmp_path,
):
    ledger = tmp_path / "usage.jsonl"
    client.responses.input_tokens.count.side_effect = RuntimeError(
        "Counting unavailable"
    )
    with pytest.raises(RuntimeError, match="Counting unavailable"):
        request_generation_once(client, messages, answer_text_format(), ledger)
    client.responses.create.assert_not_called()
    assert not ledger.exists()


@pytest.mark.parametrize(
    "text_format",
    [None, [], {}, {"name": None}, {"name": ""}, {"name": " \n\t"}, {"name": True}],
)
def test_invalid_format_metadata_is_rejected_before_any_provider_access(
    client,
    messages,
    tmp_path,
    text_format,
):
    ledger = tmp_path / "usage.jsonl"
    with pytest.raises(ValueError):
        request_generation_once(client, messages, text_format, ledger)
    client.responses.input_tokens.count.assert_not_called()
    client.responses.create.assert_not_called()
    assert not ledger.exists()


@pytest.mark.parametrize("max_output_tokens", [0, -1, True, 1.5, "500", 128001])
def test_output_allowance_is_a_positive_integer_within_the_model_limit(
    client,
    messages,
    tmp_path,
    max_output_tokens,
):
    with pytest.raises(ValueError):
        request_generation_once(
            client,
            messages,
            answer_text_format(),
            tmp_path / "usage.jsonl",
            max_output_tokens=max_output_tokens,
        )
    client.responses.input_tokens.count.assert_not_called()
    client.responses.create.assert_not_called()


@pytest.mark.parametrize("max_retries", [1, 2, None])
def test_sdk_retries_must_be_disabled_before_any_request(
    client,
    messages,
    tmp_path,
    max_retries,
):
    client.max_retries = max_retries
    with pytest.raises(ValueError):
        request_generation_once(
            client, messages, answer_text_format(), tmp_path / "usage.jsonl"
        )
    client.responses.input_tokens.count.assert_not_called()
    client.responses.create.assert_not_called()


@pytest.mark.parametrize("final_evaluation", ["false", 1, None])
def test_final_evaluation_must_be_a_real_boolean(
    client, messages, tmp_path, final_evaluation
):
    with pytest.raises(ValueError):
        request_generation_once(
            client,
            messages,
            answer_text_format(),
            tmp_path / "usage.jsonl",
            final_evaluation=final_evaluation,
        )
    client.responses.create.assert_not_called()


def test_full_request_above_the_price_band_is_rejected_before_generation(
    client,
    messages,
    tmp_path,
):
    client.responses.input_tokens.count.return_value.input_tokens = 272001
    with pytest.raises(ValueError):
        request_generation_once(
            client, messages, answer_text_format(), tmp_path / "usage.jsonl"
        )
    client.responses.create.assert_not_called()


@pytest.mark.parametrize(
    "status", ["incomplete", "failed", "cancelled", "queued", "in_progress"]
)
def test_noncompleted_response_is_accounted_before_becoming_an_operational_error(
    client,
    response,
    messages,
    tmp_path,
    status,
):
    response.status = status
    ledger = tmp_path / "usage.jsonl"
    with pytest.raises(GenerationRequestError):
        request_generation_once(client, messages, answer_text_format(), ledger)
    [record] = records(ledger)
    assert record["status"] == status
    assert record["cost_basis"] == "provider_tokens"
    assert read_budget_total_usd(ledger) == Decimal("0.000119")
    assert client.responses.create.call_count == 1


@pytest.mark.parametrize(
    "field, value",
    [
        ("input_tokens", -1),
        ("input_tokens", True),
        ("output_tokens", None),
        ("cached_tokens", 1001),
        ("cache_write_tokens", None),
    ],
)
def test_unusable_usage_records_the_reserved_bound_then_raises(
    client,
    response,
    messages,
    tmp_path,
    field,
    value,
):
    if field in ("cached_tokens", "cache_write_tokens"):
        setattr(response.usage.input_tokens_details, field, value)
    else:
        setattr(response.usage, field, value)
    ledger = tmp_path / "usage.jsonl"
    with pytest.raises(GenerationRequestError, match="usage"):
        request_generation_once(client, messages, answer_text_format(), ledger)
    [record] = records(ledger)
    assert record["status"] == "invalid_usage"
    assert record["cost_basis"] == "upper_bound"
    assert read_budget_total_usd(ledger) == Decimal("0.001149")


def test_missing_usage_is_not_silently_treated_as_zero_cost(
    client,
    response,
    messages,
    tmp_path,
):
    response.usage = None
    ledger = tmp_path / "usage.jsonl"
    with pytest.raises(GenerationRequestError, match="usage"):
        request_generation_once(client, messages, answer_text_format(), ledger)
    [record] = records(ledger)
    assert record["cost_basis"] == "upper_bound"
    assert read_budget_total_usd(ledger) == Decimal("0.001149")


def test_provider_error_is_accounted_conservatively_without_retry(
    client, messages, tmp_path
):
    client.responses.create.side_effect = OpenAIError("Synthetic transport failure")
    ledger = tmp_path / "usage.jsonl"
    with pytest.raises(GenerationRequestError):
        request_generation_once(client, messages, answer_text_format(), ledger)
    [record] = records(ledger)
    assert record["status"] == "provider_error"
    assert record["cost_basis"] == "upper_bound"
    assert read_budget_total_usd(ledger) == Decimal("0.001149")
    assert client.responses.create.call_count == 1


def test_response_is_not_returned_when_usage_cannot_be_written(
    client,
    response,
    messages,
    tmp_path,
):
    ledger = tmp_path / "usage.jsonl"

    def complete_then_block_the_ledger(**kwargs):
        # Simulate an unusable destination appearing after preflight checks.
        ledger.mkdir()
        return response

    client.responses.create.side_effect = complete_then_block_the_ledger
    with pytest.raises(OSError):
        request_generation_once(client, messages, answer_text_format(), ledger)
    assert client.responses.create.call_count == 1


def test_request_does_not_modify_messages_or_schema(client, messages, tmp_path):
    text_format = answer_text_format()
    before_messages = deepcopy(messages)
    before_format = deepcopy(text_format)
    request_generation_once(client, messages, text_format, tmp_path / "usage.jsonl")
    assert messages == before_messages
    assert text_format == before_format


def test_disabling_prompt_cache_sets_explicit_mode_and_changes_fingerprint(
    client,
    messages,
    tmp_path,
):
    text_format = answer_text_format()
    ledger = tmp_path / "usage.jsonl"

    request_generation_once(client, messages, text_format, ledger)
    request_generation_once(
        client, messages, text_format, ledger, cache_generation_prompt=False
    )

    default_call, uncached_call = client.responses.create.call_args_list
    assert "prompt_cache_options" not in default_call.kwargs
    assert uncached_call.kwargs == {
        **default_call.kwargs,
        "prompt_cache_options": {"mode": "explicit"},
    }
    assert uncached_call.kwargs["store"] is False

    default_record, uncached_record = records(ledger)
    assert default_record["request_sha256"] != uncached_record["request_sha256"]


@pytest.mark.parametrize("bad_value", [0, 1, "false", None])
def test_rejects_non_boolean_cache_generation_prompt(
    client,
    messages,
    tmp_path,
    bad_value,
):
    with pytest.raises(ValueError, match="cache_generation_prompt"):
        request_generation_once(
            client,
            messages,
            answer_text_format(),
            tmp_path / "usage.jsonl",
            cache_generation_prompt=bad_value,
        )
    client.responses.create.assert_not_called()
