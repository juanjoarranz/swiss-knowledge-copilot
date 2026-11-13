"""A durable claim prevents accidental repeat calls during final evaluation."""

import json
from pathlib import Path

import pytest
from knowledge_copilot.evaluation.answer_store import (
    claim_answer_attempt,
    write_answer_attempt,
)

from knowledge_copilot.utils.fingerprint import canonical_sha256


def task() -> dict:
    return {
        "split": "reserved",
        "question": {
            "id": "reserved-001",
            "question": "What does the frozen source establish?",
            "language": "en",
            "required_facts": [{"id": "f1", "evidence": [{"quote": "Exact span"}]}],
        },
    }


def plan() -> dict:
    return {
        "plan_fingerprint": "approved-plan",
        "question_ids": ["seed-001", "reserved-001"],
        "split_counts": {"development": 1, "reserved": 1},
    }


def attempt() -> dict:
    return {
        "schema_version": "answer-attempt.v1",
        "plan_fingerprint": "approved-plan",
        "question_id": "reserved-001",
        "split": "reserved",
        "status": "completed",
        "result": {"answer": {"status": "complete"}},
        "error": None,
        "elapsed_ms": 125.0,
    }


def test_claim_is_written_before_execution_with_frozen_identity(tmp_path: Path):
    frozen_task = task()
    claim = claim_answer_attempt(
        tmp_path, frozen_task, plan(), claimed_at_utc="2026-11-09T10:00:00Z"
    )

    assert claim == tmp_path / "reserved-001.claim.json"
    assert json.loads(claim.read_text(encoding="utf-8")) == {
        "schema_version": "answer-attempt-claim.v1",
        "plan_fingerprint": "approved-plan",
        "question_id": "reserved-001",
        "split": "reserved",
        "question_fingerprint": canonical_sha256(frozen_task["question"]),
        "claimed_at_utc": "2026-11-09T10:00:00Z",
    }


def test_second_claim_fails_without_overwriting_first(tmp_path: Path):
    original = claim_answer_attempt(
        tmp_path, task(), plan(), claimed_at_utc="2026-11-09T10:00:00Z"
    )
    before = original.read_bytes()

    with pytest.raises(FileExistsError):
        claim_answer_attempt(
            tmp_path, task(), plan(), claimed_at_utc="2026-11-09T10:01:00Z"
        )

    assert original.read_bytes() == before


@pytest.mark.parametrize(
    "change",
    [
        lambda row: row["question"].update(id="../escape"),
        lambda row: row.update(split="development"),
    ],
)
def test_invalid_task_cannot_claim_a_path(tmp_path: Path, change):
    row = task()
    change(row)

    with pytest.raises(ValueError):
        claim_answer_attempt(
            tmp_path, row, plan(), claimed_at_utc="2026-11-09T10:00:00Z"
        )

    assert list(tmp_path.iterdir()) == []


def test_completed_record_is_written_once_and_claim_remains(tmp_path: Path):
    claim = claim_answer_attempt(
        tmp_path, task(), plan(), claimed_at_utc="2026-11-09T10:00:00Z"
    )
    record = attempt()

    output = write_answer_attempt(claim, record)

    assert output == tmp_path / "reserved-001.result.json"
    assert json.loads(output.read_text(encoding="utf-8")) == record
    assert claim.is_file()
    with pytest.raises(FileExistsError):
        write_answer_attempt(claim, record)


def test_operational_failure_is_also_persisted(tmp_path: Path):
    claim = claim_answer_attempt(
        tmp_path, task(), plan(), claimed_at_utc="2026-11-09T10:00:00Z"
    )
    record = attempt()
    record.update(
        status="operational_failure",
        result=None,
        error={"class": "RuntimeError", "message": "Provider unavailable"},
    )

    output = write_answer_attempt(claim, record)

    assert json.loads(output.read_text(encoding="utf-8")) == record
    assert claim.is_file()


@pytest.mark.parametrize("field", ["plan_fingerprint", "question_id", "split"])
def test_record_must_match_claim_before_any_result_file(tmp_path: Path, field):
    claim = claim_answer_attempt(
        tmp_path, task(), plan(), claimed_at_utc="2026-11-09T10:00:00Z"
    )
    record = attempt()
    record[field] = "different"

    with pytest.raises(ValueError):
        write_answer_attempt(claim, record)

    assert list(tmp_path.glob("*.result.json")) == []
    assert claim.is_file()


def test_non_json_result_fails_before_opening_output(tmp_path: Path):
    claim = claim_answer_attempt(
        tmp_path, task(), plan(), claimed_at_utc="2026-11-09T10:00:00Z"
    )
    record = attempt()
    record["elapsed_ms"] = float("nan")

    with pytest.raises(ValueError):
        write_answer_attempt(claim, record)

    assert list(tmp_path.glob("*.result.json")) == []
    assert claim.is_file()
