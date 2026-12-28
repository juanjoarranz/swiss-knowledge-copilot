"""Check fact coverage and fully correct answer counts from reviewed records."""

import pytest

from knowledge_copilot.evaluation.answer_fact_metrics import summarize_answer_facts


def reviewed_record(category, verdicts, *, status="completed", material_error=False):
    return {
        "category": category,
        "attempt_status": status,
        "review": {
            "fact_verdicts": {
                f"f{index}": verdict for index, verdict in enumerate(verdicts, start=1)
            },
            "claims": [{"materially_incorrect": True}] if material_error else [],
        },
    }


def test_counts_facts_and_questions_with_their_own_denominators():
    records = [
        reviewed_record("answerable", ["complete", "complete", "complete"]),
        reviewed_record("multi-document", ["complete", "partial", "incorrect"]),
        reviewed_record("answerable", ["missing"], status="operational_failure"),
        reviewed_record("answerable", ["complete"], material_error=True),
        reviewed_record("ambiguous", ["complete"]),
        reviewed_record("unsupported", []),
        reviewed_record("out-of-domain", []),
    ]

    assert summarize_answer_facts(records) == {
        "required_fact_completeness": {
            "numerator": 5,
            "denominator": 8,
            "rate": 0.625,
        },
        "fully_correct_answer_rate": {
            "numerator": 1,
            "denominator": 4,
            "rate": 0.25,
        },
    }


@pytest.mark.parametrize("records", [[], [reviewed_record("ambiguous", ["complete"])]])
def test_returns_no_rate_without_eligible_questions(records):
    assert summarize_answer_facts(records) == {
        "required_fact_completeness": {
            "numerator": 0,
            "denominator": 0,
            "rate": None,
        },
        "fully_correct_answer_rate": {
            "numerator": 0,
            "denominator": 0,
            "rate": None,
        },
    }
