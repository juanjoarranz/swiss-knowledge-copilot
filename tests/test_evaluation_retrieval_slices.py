"""Check retrieval summaries by language and question category."""

from copy import deepcopy

from knowledge_copilot.evaluation.retrieval_slices import summarize_retrieval_slices


def result(question_id, language, category, score=None):
    eligible = category in {"answerable", "multi-document"}
    value = score if eligible else None
    return {
        "id": question_id,
        "language": language,
        "category": category,
        "metrics": {
            "locator_recall": value,
            "fact_recall": value,
            "fact_full_hit": value == 1.0 if eligible else None,
            "locator_reciprocal_rank": value,
        },
    }


def sample_results():
    return [
        result("q1", "en", "answerable", 1.0),
        result("q2", "fr", "answerable", 0.0),
        result("q3", "en", "multi-document", 0.5),
        result("q4", "fr", "unsupported"),
    ]


def test_overall_summary_includes_total_and_eligible_denominators():
    overall = summarize_retrieval_slices(sample_results())["overall"]

    assert overall["question_count"] == 4
    assert overall["eligible_question_count"] == 3
    assert overall["locator_recall"] == 0.5
    assert overall["fact_recall"] == 0.5
    assert overall["full_hit_count"] == 1
    assert overall["fact_full_hit_rate"] == 1 / 3
    assert overall["locator_mrr"] == 0.5


def test_language_slices_are_sorted_and_keep_small_sample_sizes_visible():
    languages = summarize_retrieval_slices(sample_results())["by_language"]

    assert list(languages) == ["en", "fr"]
    assert languages["en"]["question_count"] == 2
    assert languages["en"]["eligible_question_count"] == 2
    assert languages["en"]["fact_recall"] == 0.75
    assert languages["fr"]["question_count"] == 2
    assert languages["fr"]["eligible_question_count"] == 1
    assert languages["fr"]["fact_recall"] == 0.0


def test_category_slices_include_ineligible_behavior_without_inventing_scores():
    categories = summarize_retrieval_slices(sample_results())["by_category"]

    assert list(categories) == ["answerable", "multi-document", "unsupported"]
    assert categories["answerable"]["question_count"] == 2
    assert categories["answerable"]["eligible_question_count"] == 2
    assert categories["multi-document"]["question_count"] == 1
    assert categories["unsupported"] == {
        "question_count": 1,
        "eligible_question_count": 0,
        "full_hit_count": 0,
        "locator_recall": None,
        "fact_recall": None,
        "fact_full_hit_rate": None,
        "locator_mrr": None,
    }


def test_empty_results_have_empty_slices_and_explicit_zero_denominator():
    assert summarize_retrieval_slices([]) == {
        "overall": {
            "question_count": 0,
            "eligible_question_count": 0,
            "full_hit_count": 0,
            "locator_recall": None,
            "fact_recall": None,
            "fact_full_hit_rate": None,
            "locator_mrr": None,
        },
        "by_language": {},
        "by_category": {},
    }


def test_inputs_are_not_modified():
    results = sample_results()
    before = deepcopy(results)

    summarize_retrieval_slices(results)

    assert results == before
