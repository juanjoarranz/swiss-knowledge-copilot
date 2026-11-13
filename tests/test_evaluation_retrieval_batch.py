"""Check ordered, reproducible evaluation of a question batch."""

import pytest

from knowledge_copilot.evaluation.retrieval_batch import evaluate_retrieval_batch

# The categories that take part in the retrieval averages.
ELIGIBLE_CATEGORIES = ("answerable", "multi-document")


def make_question(question_id, category="answerable"):
    return {
        "id": question_id,
        "language": "en",
        "category": category,
        "required_facts": [],
    }


def evaluated(question):
    """Return the evaluated result of one question.

    An eligible question must carry defined metrics: `summarize_retrieval`
    rejects an eligible question with an undefined metric instead of silently
    dropping it from the denominator. An ineligible question keeps undefined
    metrics, because it never enters the averages.
    """
    eligible = question["category"] in ELIGIBLE_CATEGORIES
    return {
        "id": question["id"],
        "language": question["language"],
        "category": question["category"],
        "locator_ranks": {},
        "fact_ranks": {},
        "metrics": {
            "locator_recall": 1.0 if eligible else None,
            "fact_recall": 1.0 if eligible else None,
            "fact_full_hit": True if eligible else None,
            "locator_reciprocal_rank": 1.0 if eligible else None,
        },
    }


def test_calls_retriever_once_per_question_and_preserves_input_order():
    questions = [
        make_question("q2", "unsupported"),
        make_question("q1", "out-of-domain"),
    ]
    calls = []

    def retrieve(question):
        calls.append(question["id"])
        return evaluated(question)

    result = evaluate_retrieval_batch(questions, retrieve)

    assert calls == ["q2", "q1"]
    assert [row["id"] for row in result["results"]] == ["q2", "q1"]
    assert result["summary"]["eligible_question_count"] == 0


def test_unsupported_questions_are_evaluated_but_not_in_retrieval_average():
    questions = [make_question("q1"), make_question("q2", "unsupported")]

    def retrieve(question):
        return evaluated(question)

    report = evaluate_retrieval_batch(questions, retrieve)
    assert len(report["results"]) == 2
    assert report["summary"]["eligible_question_count"] == 1
    assert report["slices"]["overall"]["question_count"] == 2
    assert report["slices"]["by_category"]["unsupported"]["question_count"] == 1


def test_batch_of_only_ineligible_questions_keeps_results_and_empty_denominator():
    questions = [
        make_question("q1", "unsupported"),
        make_question("q2", "out-of-domain"),
    ]

    def retrieve(question):
        return evaluated(question)

    report = evaluate_retrieval_batch(questions, retrieve)

    assert [row["id"] for row in report["results"]] == ["q1", "q2"]
    assert report["summary"]["eligible_question_count"] == 0
    assert report["summary"]["locator_recall"] is None


def test_empty_question_batch_has_empty_results_and_zero_denominator():
    assert evaluate_retrieval_batch([], lambda question: None) == {
        "results": [],
        "summary": {
            "eligible_question_count": 0,
            "full_hit_count": 0,
            "locator_recall": None,
            "fact_recall": None,
            "fact_full_hit_rate": None,
            "locator_mrr": None,
        },
        "slices": {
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
        },
    }


def test_mismatched_retrieval_result_id_fails_fast():
    questions = [make_question("expected")]
    with pytest.raises(ValueError):
        evaluate_retrieval_batch(
            questions, lambda question: evaluated(make_question("other"))
        )
