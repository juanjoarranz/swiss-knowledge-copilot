"""Offline preflight controls for Build 11 exercise 5, first checkpoint.

Rates were checked against official Standard short-context pricing on
2026-10-16. Tokenizer lookup is mocked: passing these tests does not establish
that the installed tiktoken recognizes the selected generation model.
"""

from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from knowledge_copilot.generation.controls import (
    generation_cost_usd,
    generation_upper_bound_usd,
    resolve_generation_encoding,
)
from knowledge_copilot.retrieval.api_usage import ensure_budget


def test_resolves_the_selected_generator_without_substituting_another_model():
    encoding = SimpleNamespace(name="synthetic_verified_encoding")
    with patch("tiktoken.encoding_for_model", return_value=encoding) as resolve:
        result = resolve_generation_encoding()
    assert result is encoding
    resolve.assert_called_once_with("gpt-6-luna")


def test_unknown_model_mapping_is_an_explicit_error_without_encoding_fallback():
    with (
        patch(
            "tiktoken.encoding_for_model", side_effect=KeyError("unknown model")
        ) as resolve,
        patch(
            "tiktoken.get_encoding", side_effect=AssertionError("Unexpected fallback")
        ),
        pytest.raises(RuntimeError, match="gpt-6-luna"),
    ):
        resolve_generation_encoding()
    resolve.assert_called_once_with("gpt-6-luna")


def test_tokenizer_resolution_does_not_hide_unrelated_failures():
    with (
        patch(
            "tiktoken.encoding_for_model", side_effect=OSError("Encoding unavailable")
        ),
        pytest.raises(OSError, match="Encoding unavailable"),
    ):
        resolve_generation_encoding()


def test_plain_generation_cost_uses_decimal_standard_rates():
    result = generation_cost_usd(6500, 800)
    assert isinstance(result, Decimal)
    assert result == Decimal("0.00105")


def test_zero_observed_usage_costs_zero():
    assert generation_cost_usd(0, 0) == Decimal(0)


@pytest.mark.parametrize(
    "input_tokens, output_tokens, details, expected",
    [
        (1, 0, {}, "0.0000001"),
        (0, 1, {}, "0.0000005"),
        (1, 0, {"cached_input_tokens": 1}, "0.00000001"),
        (1, 0, {"cache_write_tokens": 1}, "0.000000125"),
    ],
)
def test_small_costs_are_preserved_without_rounding_to_cents(
    input_tokens,
    output_tokens,
    details,
    expected,
):
    assert generation_cost_usd(input_tokens, output_tokens, **details) == Decimal(
        expected
    )


def test_cache_read_and_write_tokens_replace_ordinary_input_without_double_counting():
    # 1,000 total input = 400 ordinary + 400 cache reads + 200 cache writes.
    assert generation_cost_usd(
        1000,
        100,
        cached_input_tokens=400,
        cache_write_tokens=200,
    ) == Decimal("0.000119")


@pytest.mark.parametrize("input_tokens", [272000, 0])
def test_short_context_pricing_accepts_its_boundaries(input_tokens):
    assert generation_cost_usd(input_tokens, 0) == (
        Decimal(input_tokens) * Decimal("0.10") / 1_000_000
    )


def test_requests_above_the_supported_price_band_are_rejected():
    with pytest.raises(ValueError):
        generation_cost_usd(272001, 1)


@pytest.mark.parametrize(
    "field",
    ["input_tokens", "output_tokens", "cached_input_tokens", "cache_write_tokens"],
)
@pytest.mark.parametrize("value", [-1, True, 1.5, "10", None])
def test_observed_counts_are_nonnegative_integers_excluding_booleans(field, value):
    counts = {
        "input_tokens": 1000,
        "output_tokens": 100,
        "cached_input_tokens": 0,
        "cache_write_tokens": 0,
    }
    counts[field] = value
    with pytest.raises(ValueError):
        generation_cost_usd(**counts)


@pytest.mark.parametrize(
    "cached, written",
    [(1001, 0), (0, 1001), (600, 500)],
)
def test_cache_token_categories_cannot_exceed_total_input(cached, written):
    with pytest.raises(ValueError):
        generation_cost_usd(
            1000,
            100,
            cached_input_tokens=cached,
            cache_write_tokens=written,
        )


def test_upper_bound_assumes_the_highest_input_rate_and_full_output_allowance():
    assert generation_upper_bound_usd(1000, 500) == Decimal("0.000375")


def test_attempt_count_includes_the_initial_request():
    assert generation_upper_bound_usd(1000, 500, attempts=3) == Decimal("0.001125")


@pytest.mark.parametrize("cached, written", [(0, 0), (1000, 0), (0, 1000), (200, 400)])
def test_upper_bound_covers_any_supported_cache_mix(cached, written):
    observed = generation_cost_usd(
        1000,
        500,
        cached_input_tokens=cached,
        cache_write_tokens=written,
    )
    assert generation_upper_bound_usd(1000, 500) >= observed


@pytest.mark.parametrize("field", ["max_input_tokens", "max_output_tokens", "attempts"])
@pytest.mark.parametrize("value", [0, -1, True, 1.5, "2", None])
def test_upper_bound_limits_are_positive_integers_excluding_booleans(field, value):
    values = {"max_input_tokens": 1000, "max_output_tokens": 500, "attempts": 1}
    values[field] = value
    with pytest.raises(ValueError):
        generation_upper_bound_usd(**values)


def test_upper_bound_refuses_a_long_context_price_band():
    with pytest.raises(ValueError):
        generation_upper_bound_usd(272001, 500)


def test_short_context_upper_bound_accepts_the_exact_input_limit():
    assert generation_upper_bound_usd(272000, 1) == Decimal("0.0340005")


def test_phase_budget_accounts_for_all_attempts_before_the_first_request():
    planned = generation_upper_bound_usd(1000, 500, attempts=3)
    with pytest.warns(UserWarning), pytest.raises(RuntimeError):
        ensure_budget(Decimal("29.999"), planned)
