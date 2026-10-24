from decimal import Decimal

import tiktoken

from knowledge_copilot.utils.validations import (
    validate_int_notboolean_notnegative,
    validate_int_notboolean_positive,
)


def resolve_generation_encoding():
    """Return the tiktoken encoding for the generation model."""
    try:
        encoding = tiktoken.encoding_for_model("gpt-6-luna")
    except KeyError:
        raise RuntimeError("tiktoken does not recognize the model 'gpt-6-luna'.")

    return encoding


INPUT_USD_PER_MILLION_TOKENS = Decimal("0.10")
CACHED_INPUT_USD_PER_MILLION_TOKENS = Decimal("0.01")
CACHE_WRITE_USD_PER_MILLION_TOKENS = Decimal("0.125")
OUTPUT_USD_PER_MILLION_TOKENS = Decimal("0.50")


def generation_cost_usd(
    input_tokens, output_tokens, *, cached_input_tokens=0, cache_write_tokens=0
) -> Decimal:
    """Compute the generation cost in USD for the Standard short-context band.

    The cost is the sum of four token buckets, each priced per million tokens:
    normal input, cached input (read), cache write, and output.

    Args:
        input_tokens: Total number of input tokens (must not exceed 272,000).
        output_tokens: Total number of output tokens.
        cached_input_tokens: Tokens served from the prompt cache. Defaults to 0.
        cache_write_tokens: Tokens written to the prompt cache. Defaults to 0.

    Returns:
        Decimal: The estimated generation cost in USD.

    Raises:
        ValueError: If any argument is not a non-negative integer (booleans are
            rejected), if ``cached_input_tokens + cache_write_tokens`` exceeds
            ``input_tokens``, or if ``input_tokens`` exceeds 272,000.
    """
    # The four counters must be non-negative integers, excluding booleans.
    params = locals()
    for key, value in params.items():
        validate_int_notboolean_notnegative(
            value, f"{key} must be a not negative integer, not a boolean"
        )

    # Cache reads plus cache writes cannot exceed the total input.
    if input_tokens < cached_input_tokens + cache_write_tokens:
        raise ValueError(
            f"cached_input_tokens ({cached_input_tokens}) + cache_write_tokens "
            f"({cache_write_tokens}) cannot exceed input_tokens ({input_tokens})"
        )

    # Reject inputs above **272,000 tokens**.
    if input_tokens > 272_000:
        raise ValueError(
            f"input_tokens ({input_tokens}) exceeds the maximum of 272,000 tokens; "
            "this function only covers the Standard short-context pricing band"
        )

    # Normal input = total input − cache reads − cache writes.
    normal_input_tokens = input_tokens - cached_input_tokens - cache_write_tokens

    result = (
        normal_input_tokens * INPUT_USD_PER_MILLION_TOKENS
        + cached_input_tokens * CACHED_INPUT_USD_PER_MILLION_TOKENS
        + cache_write_tokens * CACHE_WRITE_USD_PER_MILLION_TOKENS
        + output_tokens * OUTPUT_USD_PER_MILLION_TOKENS
    ) / Decimal(1_000_000)

    return result


def generation_upper_bound_usd(
    max_input_tokens, max_output_tokens, *, attempts=1
) -> Decimal:
    """Compute a worst-case generation cost in USD for the Standard short-context band.

    The upper bound prices all input tokens at the most expensive of the three
    input rates (normal input, cached input, cache write) and adds the full
    output cost, multiplied by the number of attempts.

    Args:
        max_input_tokens: Maximum number of input tokens (must not exceed 272,000).
        max_output_tokens: Maximum number of output tokens.
        attempts: Number of generation attempts to budget for. Defaults to 1.

    Returns:
        Decimal: The worst-case generation cost in USD.

    Raises:
        ValueError: If any argument is not a non-negative integer (booleans are
            rejected), or if ``max_input_tokens`` exceeds 272,000.
    """

    params = locals()
    for key, value in params.items():
        validate_int_notboolean_positive(
            value, f"{key} must be a positive integer, not a boolean"
        )

    max_input_usd_per_million_tokens = max(
        INPUT_USD_PER_MILLION_TOKENS,
        CACHE_WRITE_USD_PER_MILLION_TOKENS,
        CACHED_INPUT_USD_PER_MILLION_TOKENS,
    )

    if max_input_tokens > 272000:
        raise ValueError(
            f"max_input_tokens ({max_input_tokens}) exceeds the maximum of 272,000 tokens; "
            "this function only covers the Standard short-context pricing band"
        )

    result = (
        (
            max_input_tokens * max_input_usd_per_million_tokens
            + max_output_tokens * OUTPUT_USD_PER_MILLION_TOKENS
        )
        * attempts
        / Decimal(1_000_000)
    )

    return result
