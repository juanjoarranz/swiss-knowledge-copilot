from decimal import Decimal
from pathlib import Path

import pytest

from knowledge_copilot.retrieval.api_usage import (
    append_usage_record,
    ensure_budget,
    read_budget_total_usd,
)


def usage_record(call_id: str, cost_usd: str) -> dict[str, object]:
    return {
        "schema_version": "api-usage.v1",
        "call_id": call_id,
        "operation": "embedding",
        "model": "text-embedding-3-small",
        "cost_usd": cost_usd,
        "cost_basis": "provider_tokens",
    }


def test_budget_uses_accumulated_usage(tmp_path: Path):
    ledger = tmp_path / "usage.jsonl"

    append_usage_record(ledger, usage_record("call-1", "14.00"))
    append_usage_record(ledger, usage_record("call-2", "15.00"))

    spent = read_budget_total_usd(ledger)
    assert spent == Decimal("29.00")

    ensure_budget(spent, Decimal("0.50"))

    with pytest.warns(UserWarning), pytest.raises(RuntimeError):
        ensure_budget(spent, Decimal("1.01"))


def test_final_evaluation_can_use_reserve():
    with pytest.warns(UserWarning):
        ensure_budget(
            Decimal(29),
            Decimal(11),
            final_evaluation=True,
        )

    with pytest.warns(UserWarning), pytest.raises(RuntimeError):
        ensure_budget(
            Decimal(29),
            Decimal("11.01"),
            final_evaluation=True,
        )


def test_duplicate_call_does_not_change_ledger(tmp_path: Path):
    ledger = tmp_path / "usage.jsonl"
    record = usage_record("same-call", "0.01")
    append_usage_record(ledger, record)
    original = ledger.read_bytes()

    with pytest.raises(ValueError, match="Duplicate call_id"):
        append_usage_record(ledger, record)

    assert ledger.read_bytes() == original
    assert read_budget_total_usd(ledger) == Decimal("0.01")


def test_corrupt_ledger_blocks_budget_reading(tmp_path: Path):
    ledger = tmp_path / "usage.jsonl"
    ledger.write_text('{"cost_usd": "0.01"}\n', encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid usage record"):
        read_budget_total_usd(ledger)
