"""Check behavior agreement and the two abstention denominators."""

from knowledge_copilot.evaluation.answer_behavior_metrics import (
    summarize_answer_behavior,
)


def reviewed_record(expected, observed, agrees):
    return {
        "expected_behavior": expected,
        "attempt_status": (
            "operational_failure" if observed == "operational_failure" else "completed"
        ),
        "review": {"observed_behavior": observed, "behavior_agrees": agrees},
    }


def test_distinguishes_behavior_agreement_from_correct_abstention():
    records = [
        reviewed_record("abstain", "abstention", True),
        reviewed_record("disclaim", "abstention", True),
        reviewed_record("abstain", "operational_failure", False),
        reviewed_record("abstain", "partial_answer", False),
        reviewed_record("answer_with_citations", "complete_answer", True),
    ]

    assert summarize_answer_behavior(records) == {
        "behavior_agreement": {"numerator": 3, "denominator": 5, "rate": 0.6},
        "abstention_precision": {"numerator": 1, "denominator": 2, "rate": 0.5},
        "abstention_recall": {"numerator": 1, "denominator": 3, "rate": 1 / 3},
        "operational_failure_count": 1,
    }


def test_unsuitable_abstention_counts_in_both_denominators_without_credit():
    records = [reviewed_record("abstain", "abstention", False)]

    assert summarize_answer_behavior(records) == {
        "behavior_agreement": {"numerator": 0, "denominator": 1, "rate": 0.0},
        "abstention_precision": {"numerator": 0, "denominator": 1, "rate": 0.0},
        "abstention_recall": {"numerator": 0, "denominator": 1, "rate": 0.0},
        "operational_failure_count": 0,
    }


def test_no_observed_abstention_leaves_precision_undefined():
    records = [reviewed_record("abstain", "operational_failure", False)]

    assert summarize_answer_behavior(records) == {
        "behavior_agreement": {"numerator": 0, "denominator": 1, "rate": 0.0},
        "abstention_precision": {"numerator": 0, "denominator": 0, "rate": None},
        "abstention_recall": {"numerator": 0, "denominator": 1, "rate": 0.0},
        "operational_failure_count": 1,
    }


def test_empty_group_has_no_rates():
    assert summarize_answer_behavior([]) == {
        "behavior_agreement": {"numerator": 0, "denominator": 0, "rate": None},
        "abstention_precision": {"numerator": 0, "denominator": 0, "rate": None},
        "abstention_recall": {"numerator": 0, "denominator": 0, "rate": None},
        "operational_failure_count": 0,
    }
