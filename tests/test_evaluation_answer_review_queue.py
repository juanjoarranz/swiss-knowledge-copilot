"""Keep every recorded answer in the frozen human-review order."""

from copy import deepcopy

import pytest

from knowledge_copilot.evaluation.answer_review_queue import (
    build_answer_review_packets,
)

PLAN_FINGERPRINT = "frozen-answer-plan"


def task(question_id: str) -> dict:
    return {
        "split": "development",
        "question": {
            "id": question_id,
            "question": f"Frozen question {question_id}?",
            "language": "en",
            "category": "answerable",
            "expected_behavior": "answer_with_citations",
            "needs_legal_disclaimer": False,
            "required_facts": [{"id": "f1", "text": "Required fact", "evidence": []}],
        },
    }


def record(question_id: str) -> dict:
    return {
        "plan_fingerprint": PLAN_FINGERPRINT,
        "question_id": question_id,
        "split": "development",
        "question": f"Frozen question {question_id}?",
        "language": "en",
        "category": "answerable",
        "expected_behavior": "answer_with_citations",
        "required_fact_ids": ["f1"],
        "status": "completed",
        "result": {
            "answer": {
                "status": "complete",
                "claims": [{"text": "A claim", "evidence": []}],
            },
            "passages": [],
            "quote_alignments": [],
        },
        "error": None,
        "capture_dir": f"data/eval/results/answer-evaluation.v1/{question_id}",
    }


def seed_inputs() -> tuple[list[dict], list[dict]]:
    question_ids = [f"seed-{index:03d}" for index in range(1, 21)]
    return [task(question_id) for question_id in question_ids], [
        record(question_id) for question_id in reversed(question_ids)
    ]


def test_returns_all_twenty_seed_packets_in_frozen_task_order():
    tasks, records = seed_inputs()

    packets = build_answer_review_packets(tasks, records, PLAN_FINGERPRINT)

    assert len(packets) == 20
    assert [packet["question_id"] for packet in packets] == [
        f"seed-{index:03d}" for index in range(1, 21)
    ]
    assert all(packet["split"] == "development" for packet in packets)
    assert all(packet["plan_fingerprint"] == PLAN_FINGERPRINT for packet in packets)


def test_operational_failure_remains_in_the_review_queue():
    tasks, records = seed_inputs()
    failed = next(item for item in records if item["question_id"] == "seed-001")
    failed["status"] = "operational_failure"
    failed["result"] = None
    failed["error"] = {
        "class": "QuoteAlignmentError",
        "message": "Quote not found",
    }

    packets = build_answer_review_packets(tasks, records, PLAN_FINGERPRINT)

    assert len(packets) == 20
    assert packets[0]["question_id"] == "seed-001"
    assert packets[0]["attempt_status"] == "operational_failure"
    assert packets[0]["error"]["class"] == "QuoteAlignmentError"
    assert packets[0]["answer"] is None


def test_rejects_a_missing_record_instead_of_shortening_the_queue():
    tasks, records = seed_inputs()
    records.pop()

    with pytest.raises(ValueError, match="record|question|missing"):
        build_answer_review_packets(tasks, records, PLAN_FINGERPRINT)


def test_rejects_an_unrequested_record_instead_of_expanding_the_queue():
    tasks, records = seed_inputs()
    records.append(record("reserved-001"))

    with pytest.raises(ValueError, match="record|question|extra"):
        build_answer_review_packets(tasks, records, PLAN_FINGERPRINT)


def test_rejects_duplicate_task_or_record_ids():
    tasks, records = seed_inputs()
    records[-1] = deepcopy(records[0])

    with pytest.raises(ValueError, match="duplicate|record"):
        build_answer_review_packets(tasks, records, PLAN_FINGERPRINT)

    tasks, records = seed_inputs()
    tasks[-1] = deepcopy(tasks[0])

    with pytest.raises(ValueError, match="duplicate|question"):
        build_answer_review_packets(tasks, records, PLAN_FINGERPRINT)


def test_rejects_a_record_from_another_answer_plan():
    tasks, records = seed_inputs()
    records[0]["plan_fingerprint"] = "another-plan"

    with pytest.raises(ValueError, match="fingerprint|plan"):
        build_answer_review_packets(tasks, records, PLAN_FINGERPRINT)


def test_queue_does_not_mutate_or_share_nested_input_state():
    tasks, records = seed_inputs()
    before = deepcopy((tasks, records))

    packets = build_answer_review_packets(tasks, records, PLAN_FINGERPRINT)
    packets[0]["required_facts"][0]["text"] = "changed"
    packets[0]["answer"]["claims"][0]["text"] = "changed"

    assert (tasks, records) == before


def test_queue_does_not_share_nested_operational_error_state():
    tasks, records = seed_inputs()
    failed = records[0]
    failed["status"] = "operational_failure"
    failed["result"] = None
    failed["error"] = {
        "class": "QuoteAlignmentError",
        "message": "Quote not found",
        "details": {"passage_ids": ["p1"]},
    }
    before = deepcopy((tasks, records))

    packets = build_answer_review_packets(tasks, records, PLAN_FINGERPRINT)
    packets[-1]["error"]["details"]["passage_ids"].append("changed")

    assert (tasks, records) == before
