"""Attribute only newly appended API ledger records to one answer attempt."""

import json
from pathlib import Path

import pytest

from knowledge_copilot.evaluation.answer_usage import capture_attempt_usage


def usage_row(operation: str, call_id: str, cost: str, response_id=None) -> dict:
    row = {
        "schema_version": "api-usage.v1",
        "call_id": call_id,
        "operation": operation,
        "model": "gpt-6-luna"
        if operation == "generation"
        else "text-embedding-3-small",
        "cost_usd": cost,
        "cost_basis": "provider_tokens",
    }
    if operation == "generation":
        row["response_id"] = response_id
    return row


def append(path: Path, *rows: dict) -> None:
    with path.open("ab") as stream:
        for row in rows:
            stream.write(json.dumps(row).encode("utf-8") + b"\n")


def test_sums_only_new_embedding_and_generation_usage(tmp_path: Path):
    ledger = tmp_path / "api-usage.jsonl"
    append(ledger, usage_row("generation", "old", "0.900", "resp-old"))
    before = ledger.read_bytes()
    new_rows = [
        usage_row("embedding", "embed-one", "0.00002"),
        usage_row("generation", "generation-one", "0.0013", "resp-new"),
    ]
    append(ledger, *new_rows)

    usage = capture_attempt_usage(ledger, before, response_id="resp-new")

    assert usage == {
        "records": new_rows,
        "observed_usd": "0.00132",
        "embedding_call_count": 1,
        "generation_call_count": 1,
    }


def test_cached_embedding_requires_only_a_matching_generation_record(tmp_path: Path):
    ledger = tmp_path / "api-usage.jsonl"
    before = b""
    append(ledger, usage_row("generation", "generation-one", "0.001", "resp-one"))

    usage = capture_attempt_usage(ledger, before, response_id="resp-one")

    assert usage["observed_usd"] == "0.001"
    assert usage["embedding_call_count"] == 0
    assert usage["generation_call_count"] == 1


def test_pre_provider_failure_may_have_no_new_usage(tmp_path: Path):
    ledger = tmp_path / "api-usage.jsonl"
    ledger.write_bytes(b"")

    usage = capture_attempt_usage(ledger, b"", response_id=None)

    assert usage == {
        "records": [],
        "observed_usd": "0",
        "embedding_call_count": 0,
        "generation_call_count": 0,
    }


def test_generation_failure_still_includes_recorded_upper_bound(tmp_path: Path):
    ledger = tmp_path / "api-usage.jsonl"
    row = usage_row("generation", "generation-one", "0.003", None)
    row["cost_basis"] = "upper_bound"
    append(ledger, row)

    usage = capture_attempt_usage(ledger, b"", response_id=None)

    assert usage["records"] == [row]
    assert usage["observed_usd"] == "0.003"
    assert usage["generation_call_count"] == 1


def test_rewritten_ledger_is_rejected(tmp_path: Path):
    ledger = tmp_path / "api-usage.jsonl"
    append(ledger, usage_row("embedding", "old", "0.01"))
    before = ledger.read_bytes()
    ledger.write_text("changed\n", encoding="utf-8")

    with pytest.raises(ValueError, match="ledger"):
        capture_attempt_usage(ledger, before, response_id=None)


@pytest.mark.parametrize("response_id", ["resp-other", None])
def test_success_requires_its_generation_record(tmp_path: Path, response_id):
    ledger = tmp_path / "api-usage.jsonl"
    append(ledger, usage_row("generation", "generation-one", "0.001", response_id))

    with pytest.raises(ValueError, match="response"):
        capture_attempt_usage(ledger, b"", response_id="resp-one")


@pytest.mark.parametrize("cost", ["NaN", "-0.01", "not-a-number"])
def test_invalid_cost_is_rejected(tmp_path: Path, cost):
    ledger = tmp_path / "api-usage.jsonl"
    append(ledger, usage_row("generation", "generation-one", cost, "resp-one"))

    with pytest.raises(ValueError):
        capture_attempt_usage(ledger, b"", response_id="resp-one")


def test_two_generation_calls_violate_the_one_attempt_contract(tmp_path: Path):
    ledger = tmp_path / "api-usage.jsonl"
    append(
        ledger,
        usage_row("generation", "one", "0.001", "resp-one"),
        usage_row("generation", "two", "0.001", "resp-two"),
    )

    with pytest.raises(ValueError, match="generation"):
        capture_attempt_usage(ledger, b"", response_id="resp-one")
