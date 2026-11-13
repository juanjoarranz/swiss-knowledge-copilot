"""Check per-question Locator and fact retrieval metrics."""

import pytest

from knowledge_copilot.evaluation.question_metrics import question_retrieval_metrics


def test_partial_support_keeps_locator_and_fact_metrics_separate():
    metrics = question_retrieval_metrics(
        {"doc#one": 1, "doc#two": None}, {"f1": 2, "f2": None, "f3": 4}
    )
    assert metrics == {
        "locator_recall": 0.5,
        "fact_recall": 2 / 3,
        "fact_full_hit": False,
        "locator_reciprocal_rank": 1.0,
    }


def test_all_facts_found_is_full_hit():
    metrics = question_retrieval_metrics({"doc#one": 3}, {"f1": 2, "f2": 5})
    assert metrics == {
        "locator_recall": 1.0,
        "fact_recall": 1.0,
        "fact_full_hit": True,
        "locator_reciprocal_rank": 1 / 3,
    }


def test_no_hits_give_zero_recall_and_zero_reciprocal_rank():
    metrics = question_retrieval_metrics({"doc#one": None}, {"f1": None})
    assert metrics == {
        "locator_recall": 0.0,
        "fact_recall": 0.0,
        "fact_full_hit": False,
        "locator_reciprocal_rank": 0.0,
    }


def test_no_expected_items_have_undefined_metrics():
    assert question_retrieval_metrics({}, {}) == {
        "locator_recall": None,
        "fact_recall": None,
        "fact_full_hit": None,
        "locator_reciprocal_rank": None,
    }


def test_each_empty_denominator_is_independent():
    metrics = question_retrieval_metrics({}, {"f1": 1})
    assert metrics == {
        "locator_recall": None,
        "fact_recall": 1.0,
        "fact_full_hit": True,
        "locator_reciprocal_rank": None,
    }


@pytest.mark.parametrize("bad_rank", [0, -1, True, 1.5, "1"])
@pytest.mark.parametrize("field", ["locator", "fact"])
def test_invalid_ranks_are_rejected(bad_rank, field):
    locators = {"doc#one": bad_rank} if field == "locator" else {}
    facts = {"f1": bad_rank} if field == "fact" else {}
    with pytest.raises(ValueError):
        question_retrieval_metrics(locators, facts)
