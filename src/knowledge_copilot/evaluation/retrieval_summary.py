"""Aggregate retrieval metrics over eligible evaluation questions."""

from knowledge_copilot.utils.validations import validate_dict_fields

# The four metrics that must be defined for every eligible question.
METRIC_FIELDS = (
    "locator_recall",
    "fact_recall",
    "fact_full_hit",
    "locator_reciprocal_rank",
)


def summarize_retrieval(results: list[dict]) -> dict:
    """Summarize answerable and multi-document question metrics.

    Only questions whose ``category`` is ``"answerable"`` or ``"multi-document"``
    are eligible and therefore take part in the aggregation. Every eligible
    question must define all metrics listed in :data:`METRIC_FIELDS`; a missing
    metric would otherwise be excluded silently from the denominator and bias
    the reported averages.

    Args:
        results: Evaluation results, one mapping per question. Each eligible
            mapping must provide an ``id``, a ``category`` and a ``metrics``
            mapping containing every entry of :data:`METRIC_FIELDS` with a
            non-``None`` numeric value (``fact_full_hit`` is a boolean).

    Returns:
        A mapping with the number of eligible questions (``eligible_question_count``),
        the number of questions where all facts were retrieved (``full_hit_count``),
        and the aggregated metrics: ``locator_recall``, ``fact_recall``,
        ``fact_full_hit_rate`` and ``locator_mrr``. Each aggregated metric is the
        arithmetic mean over the eligible questions, or ``None`` when there are
        no eligible questions.

    Raises:
        ValueError: If an eligible question has a missing or ``None`` metric.
    """

    # An eligible question with an undefined metric must be rejected with a `ValueError`:
    # it cannot be excluded silently from the denominator.
    eligible_questions = [
        question
        for question in results
        if question.get("category") in ("answerable", "multi-document")
    ]

    for question in eligible_questions:
        validate_dict_fields(question.get("metrics"), METRIC_FIELDS, "question")
        for key, value in question.get("metrics").items():
            if value is None:
                raise ValueError(
                    f"Question {question.get('id')!r} has an undefined metric "
                    f"{key!r}: an eligible question cannot be silently "
                    "excluded from the denominator."
                )

    eligible_question_count = sum(1 for question in eligible_questions)

    full_hit_count = sum(
        1
        for question in eligible_questions
        if question.get("metrics").get("fact_full_hit") == True
    )

    locator_recall = (
        (
            sum(
                question.get("metrics").get("locator_recall")
                for question in eligible_questions
            )
            / eligible_question_count
        )
        if eligible_question_count > 0
        else None
    )

    fact_recall = (
        (
            sum(
                question.get("metrics").get("fact_recall")
                for question in eligible_questions
            )
            / eligible_question_count
        )
        if eligible_question_count > 0
        else None
    )

    fact_full_hit_rate = (
        (full_hit_count / eligible_question_count)
        if eligible_question_count > 0
        else None
    )

    locator_mrr = (
        (
            sum(
                question.get("metrics").get("locator_reciprocal_rank")
                for question in eligible_questions
            )
            / eligible_question_count
        )
        if eligible_question_count > 0
        else None
    )

    return {
        "eligible_question_count": eligible_question_count,
        "full_hit_count": full_hit_count,
        "locator_recall": locator_recall,
        "fact_recall": fact_recall,
        "fact_full_hit_rate": fact_full_hit_rate,
        "locator_mrr": locator_mrr,
    }
