from knowledge_copilot.retrieval.bm25 import BM25Index


def search_bm25(
    index: BM25Index,
    query: str,
    *,
    eligible_ids: set[str] | None = None,
    k: int = 20,
) -> list[tuple[str, float]]:
    """Return the top eligible Retrieval Units with positive BM25 scores.

    Args:
        index: BM25 index used to score the query and validate eligible IDs.
        query: Search query to score against the index.
        eligible_ids: IDs to include in the results. None allows all indexed
            IDs; an empty set yields no results. All IDs must exist in the index.
        k: Maximum number of results. Must be an integer of at least 1;
            boolean values are not accepted.

    Returns:
        Up to k (retrieval_unit_id, score) pairs, ordered by descending score
        and then ascending ID to break ties. Only positive scores are included.
        Returns an empty list if no eligible units have positive scores.

    Raises:
        ValueError: If k is invalid or an eligible ID is unknown to the index.
    """

    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k must be an integer greater than or equal to 1")

    # Reject unknown eligible IDs with `ValueError`.
    if eligible_ids is not None:
        accepted_ids = set()
        for key in index.term_frequencies:
            accepted_ids.add(key)
        for eligible_id in eligible_ids:
            if eligible_id not in accepted_ids:
                raise ValueError(f"Unknown eligible ID: {eligible_id}")

    scores = index.score(query)

    if eligible_ids == set():
        return []

    hits: dict[str, float] = {}
    for id, score in scores.items():

        if score <= 0:
            # Not Selected: score <= 0
            continue

        if eligible_ids is None:
            # Selected: eligile_ids is None
            hits[id] = score
            continue

        if id not in eligible_ids:
            # Not Selected: id is not in eligible_ids
            continue

        # Any other case: Selected
        hits[id] = score

    if hits == {}:
        return []

    sorted_hits = sorted(hits.items(), key=lambda item: (-item[1], item[0]))

    return sorted_hits[:k]
