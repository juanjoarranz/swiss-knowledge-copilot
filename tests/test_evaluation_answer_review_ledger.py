"""Check that metric inputs retain their link to the original attempts."""

from copy import deepcopy

import pytest

from knowledge_copilot.evaluation.answer_review_ledger import build_answer_review_ledger

PLAN = "exploratory-v2-plan"


@pytest.fixture
def ledger_inputs():
    packets = [
        {
            "question_id": "dev-001",
            "plan_fingerprint": PLAN,
            "split": "development",
            "language": "en",
            "category": "answerable",
            "expected_behavior": "answer_with_citations",
            "attempt_status": "completed",
            "required_facts": [{"id": "f1"}],
            "answer": {
                "status": "complete",
                "claims": [{"text": "The rule applies and has an exception."}],
            },
        },
        {
            "question_id": "reserved-001",
            "plan_fingerprint": PLAN,
            "split": "reserved",
            "language": "fr",
            "category": "answerable",
            "expected_behavior": "answer_with_citations",
            "attempt_status": "operational_failure",
            "required_facts": [{"id": "f1"}],
            "answer": None,
        },
    ]
    reviews = [
        {
            "question_id": "reserved-001",
            "plan_fingerprint": PLAN,
            "source": "reviews/reserved.md",
            "fact_verdicts": {"f1": "missing"},
            "claims": [],
            "observed_behavior": "operational_failure",
            "behavior_agrees": False,
        },
        {
            "question_id": "dev-001",
            "plan_fingerprint": PLAN,
            "source": "reviews/development.md",
            "fact_verdicts": {"f1": "partial"},
            "claims": [
                {
                    "claim_index": 0,
                    "text": "The rule applies.",
                    "cited": True,
                    "usable": True,
                    "entailed": True,
                    "materially_incorrect": False,
                },
                {
                    "claim_index": 0,
                    "text": "The rule has an exception.",
                    "cited": True,
                    "usable": False,
                    "entailed": False,
                    "materially_incorrect": True,
                },
            ],
            "observed_behavior": "partial_answer",
            "behavior_agrees": False,
        },
    ]
    return packets, reviews


def test_joins_by_id_in_packet_order_and_preserves_human_verdicts(ledger_inputs):
    packets, reviews = ledger_inputs
    before = deepcopy((packets, reviews))

    ledger = build_answer_review_ledger(packets, reviews, PLAN)

    assert ledger == {
        "schema_version": "answer-review-ledger.v1",
        "plan_fingerprint": PLAN,
        "records": [
            {
                **{
                    key: packet[key]
                    for key in (
                        "question_id",
                        "split",
                        "language",
                        "category",
                        "expected_behavior",
                        "attempt_status",
                    )
                },
                "review": review,
            }
            for packet, review in zip(packets, reversed(reviews), strict=True)
        ],
    }
    ledger["records"][0]["review"]["fact_verdicts"]["f1"] = "complete"
    assert (packets, reviews) == before


@pytest.mark.parametrize("problem", ["missing", "duplicate", "extra"])
def test_requires_exactly_one_review_per_packet(ledger_inputs, problem):
    packets, reviews = ledger_inputs
    if problem == "missing":
        reviews.pop()
    elif problem == "duplicate":
        reviews.append(deepcopy(reviews[0]))
    else:
        reviews.append({**reviews[0], "question_id": "reserved-999"})

    with pytest.raises(ValueError):
        build_answer_review_ledger(packets, reviews, PLAN)


@pytest.mark.parametrize("side", [0, 1])
def test_rejects_data_from_a_different_plan(ledger_inputs, side):
    ledger_inputs[side][0]["plan_fingerprint"] = "another-plan"

    with pytest.raises(ValueError):
        build_answer_review_ledger(*ledger_inputs, PLAN)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("fact_verdicts", {"f1": "complete"}),
        ("observed_behavior", "abstention"),
        ("behavior_agrees", True),
    ],
)
def test_failure_cannot_receive_answer_credit(ledger_inputs, field, value):
    packets, reviews = ledger_inputs
    reviews[0][field] = value

    with pytest.raises(ValueError):
        build_answer_review_ledger(packets, reviews, PLAN)


def test_failure_cannot_contribute_claims_from_a_rejected_draft(ledger_inputs):
    packets, reviews = ledger_inputs
    reviews[0]["claims"] = deepcopy(reviews[1]["claims"])

    with pytest.raises(ValueError):
        build_answer_review_ledger(packets, reviews, PLAN)


@pytest.mark.parametrize("fact_verdicts", [{}, {"f2": "complete"}, {"f1": "unknown"}])
def test_requires_a_valid_verdict_for_every_frozen_fact(ledger_inputs, fact_verdicts):
    packets, reviews = ledger_inputs
    reviews[1]["fact_verdicts"] = fact_verdicts

    with pytest.raises(ValueError):
        build_answer_review_ledger(packets, reviews, PLAN)


@pytest.mark.parametrize(
    ("field", "value"),
    [("claim_index", 1), ("claim_index", True), ("cited", False)],
)
def test_rejects_invalid_delivered_claim_references(ledger_inputs, field, value):
    packets, reviews = ledger_inputs
    reviews[1]["claims"][0][field] = value

    with pytest.raises(ValueError):
        build_answer_review_ledger(packets, reviews, PLAN)
