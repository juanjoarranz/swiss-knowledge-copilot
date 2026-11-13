"""Evaluate a fixed question batch with a supplied retrieval callable."""

from knowledge_copilot.evaluation.retrieval_slices import summarize_retrieval_slices
from knowledge_copilot.evaluation.retrieval_summary import summarize_retrieval


def evaluate_retrieval_batch(questions: list[dict], retrieve) -> dict:
    """Evaluate each question and aggregate its retrieval metrics.

    Every question is passed to the supplied ``retrieve`` callable, which is
    expected to return a mapping describing the retrieved context for that
    question. Each returned mapping is checked against the question that
    produced it and all results are summarized into a single aggregate report.

    Args:
        questions: Question mappings to evaluate. Each mapping is expected to
            carry an ``id`` key that is echoed back by ``retrieve``.
        retrieve: Callable invoked with a single question mapping and returning
            the evaluation result mapping for that question.

    Returns:
        A mapping with the per-question ``results`` in input order and a
        ``summary`` aggregating the retrieval metrics of those results.

    Raises:
        ValueError: If the ``id`` of a retrieval result does not match the ``id``
            of the question that produced it.
    """

    results = []
    for question in questions:
        question_evaluation = retrieve(question)

        if question_evaluation.get("id") != question.get("id"):
            raise ValueError(
                f"Retrieval result id {question_evaluation.get('id')!r} does not "
                f"match its question id {question.get('id')!r}."
            )
        results.append(question_evaluation)

    return {
        "results": results,
        "summary": summarize_retrieval(results),
        "slices": summarize_retrieval_slices(results),
    }
