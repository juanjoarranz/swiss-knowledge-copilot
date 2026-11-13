"""Summarize retrieval results overall and by evaluation slice."""

from knowledge_copilot.evaluation.retrieval_summary import summarize_retrieval


def summarize_retrieval_slices(results: list[dict]) -> dict:
    """Summarize retrieval results overall and per evaluation slice.

    The same batch of results is reported through three complementary views:

    - ``overall``: every result in the batch.
    - ``by_language``: one group per distinct ``language`` value.
    - ``by_category``: one group per distinct ``category`` value.

    Every group reports its sample size (``question_count``) together with the
    metrics computed by :func:`summarize_retrieval`, which include
    ``eligible_question_count`` -- the denominator used for the Recall and
    MRR averages. Comparing the two denominators shows how many questions in
    a slice were eligible for scoring.

    The groups are keyed by the validated ``language`` and ``category`` values,
    and the keys are sorted so the output stays stable regardless of the order
    of the incoming batch.

    Args:
        results: Retrieval results, each one carrying a validated ``language``
            and a validated ``category``. Both fields are required and always
            present as strings, because the slice keys are sorted; a missing
            value would mix ``None`` with text and break the sorting.

    Returns:
        A mapping with the ``overall``, ``by_language`` and ``by_category``
        summaries. Each summary is a mapping with ``question_count`` plus the
        metrics returned by :func:`summarize_retrieval` (such as ``recall``
        and ``mrr``).
    """

    # Each slice reports two denominators: all the questions in the slice
    # (`question_count`) and the eligible ones (`eligible_question_count`), which
    # are the ones used in the Recall and MRR averages.
    def summarize_group(group):
        return {
            "question_count": len(group),
            **summarize_retrieval(group),
        }

    # 1. The overall summary uses all the results.
    overall = summarize_group(results)

    # 2-4. One slice per language and per category present.
    # Sorting the names guarantees a stable output even if the original batch
    # has a different order.
    by_language = {
        language: summarize_group(
            [result for result in results if result.get("language") == language]
        )
        for language in sorted({result.get("language") for result in results})
    }

    by_category = {
        category: summarize_group(
            [result for result in results if result.get("category") == category]
        )
        for category in sorted({result.get("category") for result in results})
    }

    return {"overall": overall, "by_language": by_language, "by_category": by_category}
