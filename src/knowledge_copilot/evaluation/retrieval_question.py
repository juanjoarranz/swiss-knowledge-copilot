"""Evaluate an annotated question against an ordered list of Retrieval Units."""

from knowledge_copilot.evaluation.fact_ranks import expected_fact_ranks
from knowledge_copilot.evaluation.metrics import expected_locator_ranks
from knowledge_copilot.evaluation.question_metrics import question_retrieval_metrics
from knowledge_copilot.retrieval.fragmentation import RetrievalUnit


def evaluate_retrieval_question(
    question: dict, units: list[RetrievalUnit], *, k: int = 5
) -> dict:
    """Evaluate one annotated question against an ordered list of Retrieval Units.

    The evaluation compares the retrieved units with the evidence annotated on the
    question and derives two rankings:

    * **Locator ranks** - the 1-based position of the first retrieved unit matching
      each expected Locator (e.g. ``fadp#art-19``) in the returned list.
    * **Fact ranks** - the 1-based position of the first retrieved unit that
      supports each required fact.

    Both rankings only take the top ``k`` retrieved units into account; expected
    items that are not retrieved inside that window are reported as misses.

    Args:
        question: Annotated question. Expected keys are ``id``, ``language``,
            ``category`` and ``required_facts``; every required fact carries an
            ``evidence`` list whose entries provide a ``locator``.
        units: Retrieval Units ordered by relevance, as produced by the retriever.
        k: Maximum number of retrieved units considered when ranking.
            Defaults to ``5``.

    Returns:
        dict: Mapping with the question metadata (``id``, ``language``,
        ``category``), the computed ``locator_ranks`` and ``fact_ranks``, and the
        aggregated ``metrics`` derived from those ranks.

    Example:
        >>> result = evaluate_retrieval_question(question, units, k=5)
        >>> result["id"], sorted(result["metrics"])  # doctest: +SKIP
        ('q-001', ['fact_recall', 'locator_recall'])
    """

    evidence_locators = set()
    for fact in question.get("required_facts"):
        for evidence in fact.get("evidence"):
            locator = evidence.get("locator")
            if evidence.get("locator") not in evidence_locators:
                evidence_locators.add(locator)

    evidence_locators = sorted(evidence_locators)

    # Rank the expected locators with `expected_locator_ranks`.
    # It expects dicts with a `locator` key, so build them from `unit.locator`.
    # i.e. ['fadp#art-19']
    locator_hits = [{"locator": unit.locator} for unit in units]
    locator_ranks = expected_locator_ranks(locator_hits, evidence_locators, k=k)

    # Rank the expected facts with `expected_fact_ranks`.
    fact_ranks = expected_fact_ranks(
        units=units, facts=question.get("required_facts"), k=k
    )

    return {
        "id": question.get("id"),
        "language": question.get("language"),
        "category": question.get("category"),
        "locator_ranks": locator_ranks,
        "fact_ranks": fact_ranks,
        "metrics": question_retrieval_metrics(locator_ranks, fact_ranks),
    }
