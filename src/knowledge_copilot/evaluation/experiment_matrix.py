"""Declare the matched retrieval experiments used for development selection."""

from knowledge_copilot.utils.validations import validate_int_notboolean_positive

STRATEGIES = ("a", "b")

RETRIEVAL_PATHS = (
    "bm25",
    "vector",
    "rrf",
    "reranked",
)


def build_development_experiment_matrix(
    *, metric_top_k: int = 5, branch_k: int = 20, rrf_rank_constant: int = 60
) -> dict:
    """Return the fixed two-strategy, four-path development matrix.

    The development split evaluates every combination of the two declared
    strategies (``a`` and ``b``) with the four supported retrieval paths
    (``bm25``, ``vector``, ``rrf`` and ``reranked``), yielding eight
    experiments in total.

    The matrix is deterministic: the same arguments always produce the same
    experiment identifiers, ordering and settings, which keeps development
    selections comparable across runs.

    Args:
        metric_top_k: Number of retrieved documents considered when computing
            the ranking metrics. Must be a positive integer.
        branch_k: Number of candidates retrieved per branch before fusion
            and reranking. Must be a positive integer.
        rrf_rank_constant: Rank constant used by the reciprocal rank fusion
            (``rrf``) retrieval path. Must be a positive integer.

    Returns:
        A dictionary with the keys:

        - ``split``: Always ``"development"``.
        - ``settings``: The validated experiment settings, i.e.
          ``metric_top_k``, ``branch_k`` and ``rrf_rank_constant``.
        - ``experiments``: A list of experiment dictionaries ordered by
          strategy first and retrieval path second. Each entry contains
          ``experiment_id`` (``"development.<strategy>.<retrieval_path>"``),
          ``strategy`` and ``retrieval_path``.

    Raises:
        ValueError: If any of the supplied settings is not a positive integer
            or a boolean value.

    Example:
        >>> matrix = build_development_experiment_matrix()
        >>> matrix["split"]
        'development'
        >>> len(matrix["experiments"])
        8
        >>> matrix["experiments"][0]["experiment_id"]
        'development.a.bm25'
    """

    validate_int_notboolean_positive(metric_top_k)
    validate_int_notboolean_positive(branch_k)
    validate_int_notboolean_positive(rrf_rank_constant)

    experiments = [
        {
            "experiment_id": f"development.{strategy}.{retrieval_path}",
            "strategy": strategy,
            "retrieval_path": retrieval_path,
        }
        for strategy in STRATEGIES
        for retrieval_path in RETRIEVAL_PATHS
    ]

    return {
        "split": "development",
        "settings": {
            "metric_top_k": metric_top_k,
            "branch_k": branch_k,
            "rrf_rank_constant": rrf_rank_constant,
        },
        "experiments": experiments,
    }
