def reciprocal_rank_fusion(
    rankings: list[list[str]],
    rank_constant: int = 60,
) -> list[tuple[str, float]]:
    """Fuse ranked Retrieval Unit IDs using reciprocal rank fusion (RRF).

    Each ID receives a score equal to the sum of
    ``1 / (rank_constant + position)`` across rankings where it appears,
    with positions starting at 1.

    Args:
        rankings: Lists of Retrieval Unit IDs ordered from most to least
            relevant. IDs may appear in multiple lists, but not twice in
            the same list.
        rank_constant: Positive integer controlling the influence of rank
            position. Larger values reduce differences between positions.
            Defaults to 60; booleans are not accepted.

    Returns:
        ID-score pairs sorted by descending score, with ties broken by
        ascending ID. Returns an empty list if no IDs are provided.

    Raises:
        ValueError: If rank_constant is not a positive integer or a ranking
            contains a duplicate ID.
    """

    if (
        isinstance(rank_constant, bool)
        or not isinstance(rank_constant, int)
        or rank_constant < 1
    ):
        raise ValueError("rank_constant must be an integer greater than or equal to 1")

    scores: dict[str, float] = {}
    for ranking in rankings:
        retrieval_ids = set()
        for position, retrieval_id in enumerate(ranking, start=1):

            if retrieval_id in retrieval_ids:
                raise ValueError(
                    f"Repeated retrieval_id within a ranking: {retrieval_id}"
                )

            scores[retrieval_id] = scores.get(retrieval_id, 0.0) + (
                1 / (rank_constant + position)
            )
            retrieval_ids.add(retrieval_id)

    return sorted(scores.items(), key=lambda item: (-item[1], item[0]))
