"""Find the first retrieval rank supporting each annotated fact."""


from knowledge_copilot.evaluation.span_match import retrieval_unit_contains_span
from knowledge_copilot.retrieval.fragmentation import RetrievalUnit
from knowledge_copilot.utils.validations import validate_int_notboolean_positive


def expected_fact_ranks(
    units: list[RetrievalUnit], facts: list[dict], *, k: int = 5
) -> dict[str, int | None]:
    """Compute the first retrieval rank that supports each annotated fact.

    The retrieval units are expected to be sorted by relevance (best match
    first), so the position of a unit inside ``units`` is its 1-based rank.
    Only the leading ``k`` units are inspected, and a fact is considered
    supported as soon as one inspected unit contains at least one of its
    accepted evidence spans.

    Args:
        units: Retrieval units ordered by retrieval score (best match first).
        facts: Annotated facts. Each fact must expose an ``id`` and an
            ``evidence`` collection of accepted evidence spans.
        k: Maximum number of leading retrieval units to inspect.

    Returns:
        A mapping from fact id to the 1-based rank of the first unit that
        supports it, or ``None`` when none of the inspected units supports the
        fact (i.e. it was not retrieved within the top ``k``).

    Raises:
        ValueError: If ``k`` is not a positive integer.

    Example:
        >>> expected_fact_ranks(units, facts, k=5)
        {'fact-1': 1, 'fact-2': None}
    """

    validate_int_notboolean_positive(k, "k must be a positive integer")

    # Every fact starts without support: None means "not found in the top k".
    ranks: dict[str, int | None] = {fact["id"]: None for fact in facts}

    # units holds the RetrievalUnits in retrieval order; the first one takes rank 1.
    for index, unit in enumerate(units[:k], start=1):
        for fact in facts:
            # Only the FIRST rank supporting the fact is kept.
            if ranks[fact["id"]] is not None:
                continue

            # It is enough for ONE of the accepted Evidence Spans to fit in the passage.
            if any(
                retrieval_unit_contains_span(unit, span) for span in fact["evidence"]
            ):
                ranks[fact["id"]] = index

    return ranks
