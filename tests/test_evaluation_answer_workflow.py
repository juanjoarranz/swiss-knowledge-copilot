"""Connect one claimed answer attempt to capture, usage and durable output."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from knowledge_copilot.evaluation.answer_workflow import run_answer_attempt
from knowledge_copilot.generation import pipeline


def task() -> dict:
    return {
        "split": "development",
        "question": {
            "id": "dev-001",
            "question": "Frozen question?",
            "language": "en",
            "category": "answerable",
            "expected_behavior": "answer_with_citations",
            "required_facts": [{"id": "f1"}],
        },
    }


def plan() -> dict:
    return {
        "plan_fingerprint": "approved-plan",
        "question_ids": ["dev-001"],
        "split_counts": {"development": 1, "reserved": 0},
        "retrieval": {
            "strategy": "a",
            "path": "reranked",
            "doc_id": None,
            "source_language": None,
            "publisher": None,
        },
        "generation": {"max_output_tokens": 2048},
    }


def clock():
    ticks = iter((0.0, 0.125))
    return lambda: next(ticks)


def append_usage(path: Path, *, response_id: str):
    row = {
        "schema_version": "api-usage.v1",
        "call_id": "call-one",
        "operation": "generation",
        "model": "gpt-6-luna",
        "response_id": response_id,
        "cost_usd": "0.00125",
        "cost_basis": "provider_tokens",
    }
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row) + "\n")


def test_success_claims_before_call_and_persists_captures_and_usage(
    tmp_path: Path, monkeypatch
):
    output_dir = tmp_path / "attempts"
    ledger = tmp_path / "usage.jsonl"
    ledger.write_bytes(b"")
    passages = [{"citation_id": "S1", "text": "Frozen passage"}]
    response = SimpleNamespace(
        model_dump=lambda **kwargs: {"id": "resp-one", "model": "gpt-6-luna"}
    )
    monkeypatch.setattr(
        pipeline,
        "build_answer_input",
        lambda question, selected, *, language: [{"role": "user", "content": question}],
    )
    monkeypatch.setattr(
        pipeline,
        "prepare_generation_response",
        lambda raw, selected, *, language: {"answer": {"status": "complete"}},
    )
    calls = []

    def answer(question, **kwargs):
        assert (output_dir / "dev-001.claim.json").is_file()
        calls.append(question)
        pipeline.build_answer_input(question, passages, language="en")
        append_usage(ledger, response_id="resp-one")
        pipeline.prepare_generation_response(response, passages, language="en")
        return {
            "question": question,
            "language": "en",
            "answer": {"status": "complete"},
            "generation": {"response_id": "resp-one"},
            "retrieval": {"strategy": "a", "path": "reranked"},
        }

    record = run_answer_attempt(
        task(),
        plan(),
        output_dir=output_dir,
        usage_path=ledger,
        answer=answer,
        clock=clock(),
        claimed_at_utc="2026-11-09T10:00:00Z",
    )

    assert calls == ["Frozen question?"]
    assert record["status"] == "completed"
    assert record["question"] == "Frozen question?"
    assert record["language"] == "en"
    assert record["usage"]["observed_usd"] == "0.00125"
    assert record["usage"]["generation_call_count"] == 1
    assert record["retry_count"] == 0
    assert record["capture_dir"] == "dev-001"
    assert json.loads((output_dir / "dev-001" / "input.json").read_text()) == [
        {"role": "user", "content": "Frozen question?"}
    ]
    assert (
        json.loads((output_dir / "dev-001" / "response.json").read_text())["response"][
            "id"
        ]
        == "resp-one"
    )
    assert json.loads((output_dir / "dev-001.result.json").read_text()) == record


def test_failed_call_still_writes_operational_failure_and_zero_usage(tmp_path: Path):
    output_dir = tmp_path / "attempts"
    ledger = tmp_path / "usage.jsonl"
    ledger.write_bytes(b"")
    calls = []

    def fail(question, **kwargs):
        assert (output_dir / "dev-001.claim.json").is_file()
        calls.append(question)
        raise RuntimeError("Provider unavailable")

    record = run_answer_attempt(
        task(),
        plan(),
        output_dir=output_dir,
        usage_path=ledger,
        answer=fail,
        clock=clock(),
        claimed_at_utc="2026-11-09T10:00:00Z",
    )

    assert calls == ["Frozen question?"]
    assert record["status"] == "operational_failure"
    assert record["error"]["class"] == "RuntimeError"
    assert record["result"] is None
    assert record["usage"]["observed_usd"] == "0"
    assert (output_dir / "dev-001.claim.json").is_file()
    assert (output_dir / "dev-001.result.json").is_file()


def test_existing_claim_stops_second_attempt_before_answer_call(tmp_path: Path):
    output_dir = tmp_path / "attempts"
    ledger = tmp_path / "usage.jsonl"
    ledger.write_bytes(b"")
    calls = []

    def fail(question, **kwargs):
        calls.append(question)
        raise RuntimeError("First attempt failed")

    run_answer_attempt(
        task(),
        plan(),
        output_dir=output_dir,
        usage_path=ledger,
        answer=fail,
        clock=clock(),
        claimed_at_utc="2026-11-09T10:00:00Z",
    )
    with pytest.raises(FileExistsError):
        run_answer_attempt(
            task(),
            plan(),
            output_dir=output_dir,
            usage_path=ledger,
            answer=fail,
            clock=clock(),
            claimed_at_utc="2026-11-09T10:01:00Z",
        )

    assert calls == ["Frozen question?"]


def test_missing_usage_for_success_fails_closed_with_claim_intact(tmp_path: Path):
    output_dir = tmp_path / "attempts"
    ledger = tmp_path / "usage.jsonl"
    ledger.write_bytes(b"")

    def answer(question, **kwargs):
        return {
            "question": question,
            "language": "en",
            "answer": {"status": "complete"},
            "generation": {"response_id": "resp-one"},
        }

    with pytest.raises(ValueError, match="response"):
        run_answer_attempt(
            task(),
            plan(),
            output_dir=output_dir,
            usage_path=ledger,
            answer=answer,
            clock=clock(),
            claimed_at_utc="2026-11-09T10:00:00Z",
        )

    assert (output_dir / "dev-001.claim.json").is_file()
    assert not (output_dir / "dev-001.result.json").exists()
