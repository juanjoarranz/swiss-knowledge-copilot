"""Check eligible-question macro retrieval summaries."""

import pytest

from knowledge_copilot.evaluation.retrieval_summary import summarize_retrieval


def row(category, locator, fact, full, reciprocal):
    return {
        "category": category,
        "metrics": {
            "locator_recall": locator,
            "fact_recall": fact,
            "fact_full_hit": full,
            "locator_reciprocal_rank": reciprocal,
        },
    }


def test_macro_averages_use_only_eligible_questions():
    results = [
        row("answerable", 1.0, 1.0, True, 1.0),
        row("multi-document", 0.5, 0.25, False, 0.5),
        row("ambiguous", 0.0, 0.0, False, 0.0),
        row("unsupported", None, None, None, None),
        row("out-of-domain", None, None, None, None),
    ]
    assert summarize_retrieval(results) == {
        "eligible_question_count": 2,
        "full_hit_count": 1,
        "locator_recall": 0.75,
        "fact_recall": 0.625,
        "fact_full_hit_rate": 0.5,
        "locator_mrr": 0.75,
    }


def test_no_eligible_questions_produces_undefined_rates():
    assert summarize_retrieval([row("unsupported", None, None, None, None)]) == {
        "eligible_question_count": 0,
        "full_hit_count": 0,
        "locator_recall": None,
        "fact_recall": None,
        "fact_full_hit_rate": None,
        "locator_mrr": None,
    }


def test_zero_scores_are_included_in_the_denominator():
    results = [
        row("answerable", 1.0, 1.0, True, 1.0),
        row("answerable", 0.0, 0.0, False, 0.0),
    ]
    summary = summarize_retrieval(results)
    assert summary["eligible_question_count"] == 2
    assert summary["locator_recall"] == 0.5
    assert summary["fact_recall"] == 0.5
    assert summary["fact_full_hit_rate"] == 0.5
    assert summary["locator_mrr"] == 0.5


@pytest.mark.parametrize(
    "field", ["locator_recall", "fact_recall", "fact_full_hit", "locator_reciprocal_rank"]
)
def test_eligible_question_with_undefined_metric_is_rejected(field):
    result = row("answerable", 1.0, 1.0, True, 1.0)
    result["metrics"][field] = None
    with pytest.raises(ValueError):
        summarize_retrieval([result])
