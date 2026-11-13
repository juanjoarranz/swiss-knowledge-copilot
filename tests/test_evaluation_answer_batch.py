"""Advance through frozen answer tasks without repeating claimed questions."""

import json
from pathlib import Path

import pytest

from knowledge_copilot.evaluation.answer_batch import run_answer_batch
from knowledge_copilot.evaluation.answer_store import (
    claim_answer_attempt,
    write_answer_attempt,
)


def plan() -> dict:
    return {
        "plan_fingerprint": "approved-plan",
        "question_count": 3,
        "question_ids": ["seed-001", "dev-001", "reserved-001"],
        "split_counts": {"development": 2, "reserved": 1},
    }


def tasks() -> list[dict]:
    return [
        {
            "split": (
                "reserved" if question_id.startswith("reserved") else "development"
            ),
            "question": {"id": question_id, "question": f"Question {question_id}?"},
        }
        for question_id in plan()["question_ids"]
    ]


def persist(task, plan, *, output_dir, status="completed", **kwargs):
    claim = claim_answer_attempt(
        output_dir, task, plan, claimed_at_utc="2026-11-09T10:00:00Z"
    )
    record = {
        "schema_version": "answer-attempt.v1",
        "plan_fingerprint": plan["plan_fingerprint"],
        "question_id": task["question"]["id"],
        "split": task["split"],
        "status": status,
    }
    write_answer_attempt(claim, record)
    return record


def run(
    tmp_path: Path,
    *,
    max_new_attempts: int,
    run_attempt,
    allow_recorded_failures: bool = False,
):
    acknowledgement = (
        {"allow_recorded_failures": True} if allow_recorded_failures else {}
    )
    return run_answer_batch(
        tasks(),
        plan(),
        output_dir=tmp_path / "attempts",
        usage_path=tmp_path / "usage.jsonl",
        answer=lambda *_args, **_kwargs: None,
        clock=lambda: 0.0,
        claimed_at_utc="2026-11-09T10:00:00Z",
        max_new_attempts=max_new_attempts,
        run_attempt=run_attempt,
        **acknowledgement,
    )


def test_small_batch_pauses_before_reserved_and_keeps_plan_order(tmp_path: Path):
    called = []

    def attempt(task, plan, **kwargs):
        called.append(task["question"]["id"])
        return persist(task, plan, **kwargs)

    progress = run(tmp_path, max_new_attempts=2, run_attempt=attempt)

    assert called == ["seed-001", "dev-001"]
    assert progress == {
        "schema_version": "answer-batch-progress.v1",
        "plan_fingerprint": "approved-plan",
        "status": "paused",
        "recorded_count": 2,
        "new_attempt_count": 2,
        "next_question_id": "reserved-001",
    }
    assert not (tmp_path / "attempts" / "reserved-001.claim.json").exists()


def test_resume_skips_verified_completed_prefix_without_repeating_calls(tmp_path: Path):
    called = []

    def attempt(task, plan, **kwargs):
        called.append(task["question"]["id"])
        return persist(task, plan, **kwargs)

    run(tmp_path, max_new_attempts=2, run_attempt=attempt)
    progress = run(tmp_path, max_new_attempts=2, run_attempt=attempt)

    assert called == ["seed-001", "dev-001", "reserved-001"]
    assert progress["status"] == "complete"
    assert progress["recorded_count"] == 3
    assert progress["new_attempt_count"] == 1
    assert progress["next_question_id"] is None


@pytest.mark.parametrize("allow_recorded_failures", [False, True])
def test_dangling_claim_blocks_every_new_call(tmp_path: Path, allow_recorded_failures):
    output_dir = tmp_path / "attempts"
    claim_answer_attempt(
        output_dir, tasks()[0], plan(), claimed_at_utc="2026-11-09T10:00:00Z"
    )
    called = []

    with pytest.raises(RuntimeError, match="claim"):
        run(
            tmp_path,
            max_new_attempts=3,
            run_attempt=lambda *args, **kwargs: called.append(1),
            allow_recorded_failures=allow_recorded_failures,
        )

    assert called == []


def test_out_of_order_existing_result_blocks_every_new_call(tmp_path: Path):
    persist(tasks()[1], plan(), output_dir=tmp_path / "attempts")
    called = []

    with pytest.raises(ValueError, match="order"):
        run(
            tmp_path,
            max_new_attempts=3,
            run_attempt=lambda *args, **kwargs: called.append(1),
        )

    assert called == []


@pytest.mark.parametrize("allow_recorded_failures", [False, True])
def test_operational_failure_stops_batch_before_later_questions(
    tmp_path: Path,
    allow_recorded_failures,
):
    called = []

    def attempt(task, plan, **kwargs):
        question_id = task["question"]["id"]
        called.append(question_id)
        status = "operational_failure" if question_id == "dev-001" else "completed"
        return persist(task, plan, status=status, **kwargs)

    progress = run(
        tmp_path,
        max_new_attempts=3,
        run_attempt=attempt,
        allow_recorded_failures=allow_recorded_failures,
    )

    assert called == ["seed-001", "dev-001"]
    assert progress["status"] == "blocked"
    assert progress["recorded_count"] == 2
    assert progress["new_attempt_count"] == 2
    assert progress["next_question_id"] is None
    assert not (tmp_path / "attempts" / "reserved-001.claim.json").exists()


def test_changed_task_order_is_rejected_before_any_claim(tmp_path: Path):
    reordered = tasks()
    reordered.reverse()

    with pytest.raises(ValueError, match="order"):
        run_answer_batch(
            reordered,
            plan(),
            output_dir=tmp_path / "attempts",
            usage_path=tmp_path / "usage.jsonl",
            answer=lambda *_args, **_kwargs: None,
            clock=lambda: 0.0,
            claimed_at_utc="2026-11-09T10:00:00Z",
            max_new_attempts=3,
            run_attempt=persist,
        )

    assert not (tmp_path / "attempts").exists()


@pytest.mark.parametrize("allow_recorded_failures", [False, True])
def test_tampered_existing_result_blocks_resume(
    tmp_path: Path, allow_recorded_failures
):
    persist(
        tasks()[0],
        plan(),
        output_dir=tmp_path / "attempts",
        status="operational_failure",
    )
    path = tmp_path / "attempts" / "seed-001.result.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    record["plan_fingerprint"] = "other-plan"
    path.write_text(json.dumps(record), encoding="utf-8")

    with pytest.raises(ValueError, match="result"):
        run(
            tmp_path,
            max_new_attempts=3,
            run_attempt=persist,
            allow_recorded_failures=allow_recorded_failures,
        )


def test_previous_operational_failure_blocks_resume(tmp_path: Path):
    persist(
        tasks()[0],
        plan(),
        output_dir=tmp_path / "attempts",
        status="operational_failure",
    )
    called = []

    with pytest.raises(RuntimeError, match="failure"):
        run(
            tmp_path,
            max_new_attempts=3,
            run_attempt=lambda *args, **kwargs: called.append(1),
        )

    assert called == []


def test_acknowledged_failure_is_skipped_without_repeating_its_call(tmp_path: Path):
    persist(
        tasks()[0],
        plan(),
        output_dir=tmp_path / "attempts",
        status="operational_failure",
    )
    called = []

    def attempt(task, plan, **kwargs):
        called.append(task["question"]["id"])
        return persist(task, plan, **kwargs)

    progress = run(
        tmp_path,
        max_new_attempts=1,
        run_attempt=attempt,
        allow_recorded_failures=True,
    )

    assert called == ["dev-001"]
    assert progress["status"] == "paused"
    assert progress["recorded_count"] == 2
    assert progress["new_attempt_count"] == 1
    assert progress["next_question_id"] == "reserved-001"


def test_acknowledged_finished_batch_reports_its_failure(tmp_path: Path):
    for index, task in enumerate(tasks()):
        persist(
            task,
            plan(),
            output_dir=tmp_path / "attempts",
            status="operational_failure" if index == 0 else "completed",
        )

    progress = run(
        tmp_path,
        max_new_attempts=0,
        run_attempt=lambda *args, **kwargs: None,
        allow_recorded_failures=True,
    )

    assert progress["status"] == "complete_with_failures"
    assert progress["recorded_count"] == 3
    assert progress["new_attempt_count"] == 0
    assert progress["next_question_id"] is None


def test_finishing_remaining_questions_preserves_acknowledged_failure(tmp_path: Path):
    persist(
        tasks()[0],
        plan(),
        output_dir=tmp_path / "attempts",
        status="operational_failure",
    )
    called = []

    def attempt(task, plan, **kwargs):
        called.append(task["question"]["id"])
        return persist(task, plan, **kwargs)

    progress = run(
        tmp_path,
        max_new_attempts=3,
        run_attempt=attempt,
        allow_recorded_failures=True,
    )

    assert called == ["dev-001", "reserved-001"]
    assert progress["status"] == "complete_with_failures"
    assert progress["recorded_count"] == 3
    assert progress["new_attempt_count"] == 2
    assert progress["next_question_id"] is None


def test_changed_task_split_is_rejected_before_any_claim(tmp_path: Path):
    changed = tasks()
    changed[0]["split"] = "reserved"

    with pytest.raises(ValueError, match="split"):
        run_answer_batch(
            changed,
            plan(),
            output_dir=tmp_path / "attempts",
            usage_path=tmp_path / "usage.jsonl",
            answer=lambda *_args, **_kwargs: None,
            clock=lambda: 0.0,
            claimed_at_utc="2026-11-09T10:00:00Z",
            max_new_attempts=3,
            run_attempt=persist,
        )

    assert not (tmp_path / "attempts").exists()


def test_result_without_claim_blocks_every_new_call(tmp_path: Path):
    output_dir = tmp_path / "attempts"
    persist(tasks()[0], plan(), output_dir=output_dir)
    (output_dir / "seed-001.claim.json").unlink()
    called = []

    with pytest.raises(ValueError, match="claim"):
        run(
            tmp_path,
            max_new_attempts=3,
            run_attempt=lambda *args, **kwargs: called.append(1),
        )

    assert called == []


@pytest.mark.parametrize("allow_recorded_failures", [False, True])
def test_changed_question_fingerprint_blocks_resume(
    tmp_path: Path, allow_recorded_failures
):
    output_dir = tmp_path / "attempts"
    persist(tasks()[0], plan(), output_dir=output_dir, status="operational_failure")
    claim_path = output_dir / "seed-001.claim.json"
    claim = json.loads(claim_path.read_text(encoding="utf-8"))
    claim["question_fingerprint"] = "changed-question"
    claim_path.write_text(json.dumps(claim), encoding="utf-8")
    called = []

    with pytest.raises(ValueError, match="claim"):
        run(
            tmp_path,
            max_new_attempts=3,
            run_attempt=lambda *args, **kwargs: called.append(1),
            allow_recorded_failures=allow_recorded_failures,
        )

    assert called == []


def test_later_dangling_claim_is_checked_before_starting_missing_prefix(tmp_path: Path):
    claim_answer_attempt(
        tmp_path / "attempts",
        tasks()[2],
        plan(),
        claimed_at_utc="2026-11-09T10:00:00Z",
    )
    called = []

    with pytest.raises(RuntimeError, match="claim"):
        run(
            tmp_path,
            max_new_attempts=3,
            run_attempt=lambda *args, **kwargs: called.append(1),
        )

    assert called == []


def test_zero_limit_pauses_without_creating_claims(tmp_path: Path):
    called = []
    progress = run(
        tmp_path,
        max_new_attempts=0,
        run_attempt=lambda *args, **kwargs: called.append(1),
    )

    assert called == []
    assert progress["status"] == "paused"
    assert progress["recorded_count"] == progress["new_attempt_count"] == 0
    assert progress["next_question_id"] == "seed-001"
    assert not (tmp_path / "attempts").exists()


def test_complete_batch_never_invokes_runner_again(tmp_path: Path):
    for task in tasks():
        persist(task, plan(), output_dir=tmp_path / "attempts")
    called = []

    progress = run(
        tmp_path,
        max_new_attempts=3,
        run_attempt=lambda *args, **kwargs: called.append(1),
    )

    assert called == []
    assert progress["status"] == "complete"
    assert progress["recorded_count"] == 3
    assert progress["new_attempt_count"] == 0
    assert progress["next_question_id"] is None
