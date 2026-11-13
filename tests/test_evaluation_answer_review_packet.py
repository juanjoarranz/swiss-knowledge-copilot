"""Prepare source-and-answer packets without making human review decisions."""

import json
from copy import deepcopy

import pytest
from knowledge_copilot.evaluation.answer_review_packet import (
    build_answer_review_packet,
)


def task() -> dict:
    return {
        "split": "development",
        "question": {
            "id": "seed-002",
            "question": "What does the frozen source require?",
            "language": "en",
            "category": "answerable",
            "expected_behavior": "answer_with_citations",
            "needs_legal_disclaimer": False,
            "required_facts": [
                {
                    "id": "f1",
                    "text": "The source requires a documented assessment.",
                    "evidence": [
                        {
                            "source_unit_id": "unit-1",
                            "locator": "law#article-1",
                            "quote": "documented assessment",
                        }
                    ],
                }
            ],
        },
    }


def recorded_result() -> dict:
    return {
        "schema_version": "answer-attempt.v1",
        "plan_fingerprint": "frozen-plan",
        "question_id": "seed-002",
        "split": "development",
        "question": "What does the frozen source require?",
        "language": "en",
        "category": "answerable",
        "expected_behavior": "answer_with_citations",
        "required_fact_ids": ["f1"],
        "status": "completed",
        "result": {
            "answer": {
                "status": "complete",
                "language": "en",
                "claims": [
                    {
                        "text": "An assessment must be documented.",
                        "evidence": [
                            {"citation_id": "S1", "quote": "documented assessment"}
                        ],
                    }
                ],
                "unsupported_parts": [],
                "caveats": [],
                "abstention_reason": None,
                "needs_legal_disclaimer": False,
            },
            "passages": [
                {
                    "citation_id": "S1",
                    "source_unit_id": "unit-1",
                    "locator": "law#article-1",
                    "text": "A documented assessment is required.",
                }
            ],
            "quote_alignments": [{"citation_id": "S1", "matched": True}],
        },
        "error": None,
        "capture_dir": "data/eval/results/answer-evaluation.v1/seed-002",
    }


def test_packet_places_frozen_facts_beside_answer_and_cited_passages():
    packet = build_answer_review_packet(task(), recorded_result())

    assert packet["schema_version"] == "answer-review-packet.v1"
    assert packet["plan_fingerprint"] == "frozen-plan"
    assert packet["question_id"] == "seed-002"
    assert packet["split"] == "development"
    assert packet["question"] == "What does the frozen source require?"
    assert packet["language"] == "en"
    assert packet["category"] == "answerable"
    assert packet["expected_behavior"] == "answer_with_citations"
    assert packet["needs_legal_disclaimer"] is False
    assert packet["required_facts"] == task()["question"]["required_facts"]
    assert packet["attempt_status"] == "completed"
    assert packet["answer"] == recorded_result()["result"]["answer"]
    assert packet["passages"] == recorded_result()["result"]["passages"]
    assert packet["quote_alignments"] == recorded_result()["result"][
        "quote_alignments"
    ]
    assert packet["error"] is None
    assert packet["capture_dir"] == recorded_result()["capture_dir"]
    assert "review" not in packet
    json.dumps(packet, ensure_ascii=False, allow_nan=False)


def test_operational_failure_keeps_question_and_error_without_fake_answer():
    result = recorded_result()
    result["status"] = "operational_failure"
    result["result"] = None
    result["error"] = {
        "class": "QuoteAlignmentError",
        "message": "Quote not found in the passage",
    }

    packet = build_answer_review_packet(task(), result)

    assert packet["required_facts"] == task()["question"]["required_facts"]
    assert packet["attempt_status"] == "operational_failure"
    assert packet["answer"] is None
    assert packet["passages"] == []
    assert packet["quote_alignments"] == []
    assert packet["error"] == result["error"]
    assert "review" not in packet


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("question_id", "reserved-002"),
        ("split", "reserved"),
        ("question", "Changed wording"),
        ("language", "fr"),
        ("category", "unsupported"),
        ("expected_behavior", "abstain"),
        ("required_fact_ids", ["f2"]),
    ],
)
def test_packet_rejects_a_result_for_a_different_frozen_question(field, value):
    result = recorded_result()
    result[field] = value

    with pytest.raises(ValueError):
        build_answer_review_packet(task(), result)


@pytest.mark.parametrize(
    ("status", "payload", "error"),
    [
        ("completed", None, None),
        ("operational_failure", {"answer": {}}, {"class": "SomeError"}),
        ("operational_failure", None, None),
    ],
)
def test_packet_rejects_inconsistent_attempt_outcomes(status, payload, error):
    result = recorded_result()
    result.update(status=status, result=payload, error=error)

    with pytest.raises(ValueError):
        build_answer_review_packet(task(), result)


def test_packet_is_independent_of_frozen_and_recorded_inputs():
    frozen_task = task()
    result = recorded_result()
    original = deepcopy((frozen_task, result))

    packet = build_answer_review_packet(frozen_task, result)
    packet["required_facts"][0]["evidence"][0]["quote"] = "changed"
    packet["answer"]["claims"][0]["text"] = "changed"
    packet["passages"][0]["text"] = "changed"

    assert (frozen_task, result) == original
