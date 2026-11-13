"""Declare the retrieval configuration selected from development evidence."""

from copy import deepcopy

from knowledge_copilot.utils.fingerprint import canonical_sha256
from knowledge_copilot.utils.validations import (
    validate_dict_fields,
    validate_nonempty_string,
)

# The canonical order of the eight development experiments: strategy A/B x
# BM25/vector/RRF/reranked. The comparison rows must keep exactly this order.
EXPECTED_EXPERIMENT_IDS = (
    "development.a.bm25",
    "development.a.vector",
    "development.a.rrf",
    "development.a.reranked",
    "development.b.bm25",
    "development.b.vector",
    "development.b.rrf",
    "development.b.reranked",
)

# The four metrics of the controlled comparison. Every row must expose exactly
# these four, and none of them may be undefined.
METRIC_NAMES = (
    "locator_recall",
    "fact_recall",
    "fact_full_hit_rate",
    "locator_mrr",
)


def declare_development_selection(
    comparison: dict,
    *,
    selected_experiment_id: str,
    rationale: str,
    decided_at_utc: str,
) -> dict:
    """Return a fingerprinted, development-only configuration selection.

    This function registers a HUMAN decision over the development evidence: it
    records which of the eight development experiments was chosen, the
    configuration that describes it, the evidence that supports it and a
    fingerprint of that decision.

    It deliberately does NOT rank the experiments, does NOT build a composite
    score and does NOT read the ``reserved`` split. The comparison is the only
    source of truth: the decision is expressed over the eight comparable rows
    and over the controlled comparisons where the selection was the candidate.

    The ``decided_at_utc`` timestamp describes WHEN the decision was taken,
    not WHAT was decided, so it is excluded from the fingerprint: the same
    decision taken at a later moment keeps the same ``selection_fingerprint``,
    while any change in the experimental content of the decision changes it.

    Args:
        comparison: A ``development-retrieval-comparison.v1`` dictionary holding
            the eight comparable ``rows``, the ten ``controlled_comparisons``,
            the shared ``settings`` and the ``source_run_set_fingerprint``.
        selected_experiment_id: The id of the selected experiment. It must be
            one of the eight ``development`` experiment ids: a ``reserved`` id
            or an unknown one is rejected.
        rationale: The human explanation of the decision. It must be a
            non-empty string, and it is stored normalized (stripped of its
            surrounding whitespace).
        decided_at_utc: ISO-8601 UTC timestamp of the decision. It is reported
            in the result but it does not take part in the fingerprint.

    Returns:
        A ``development-retrieval-selection.v1`` dictionary holding the
        ``selected_configuration`` (the strategy, the retrieval path and the
        shared settings), the ``selected_evidence`` (a deep copy of the
        selected row), the ``supporting_comparisons`` (the controlled
        comparisons where the selection was the candidate), the explicit
        ``selection_policy``, the normalized ``rationale`` and the
        ``selection_fingerprint``.

        It also states the scope of the decision: ``selection_scope`` is
        ``"development-only"`` and ``reserved_status`` is ``"locked-unseen"``,
        so a reader can tell that nothing of the reserved split was read.

        Every structure taken from the comparison is copied: declaring a
        selection can never modify the comparison it came from.

    Raises:
        ValueError: If the comparison is not a development comparison of eight
            rows in the canonical order, if the selected experiment id is not
            one of those eight rows, if the rationale is empty or not a string,
            or if a metric of the comparison is missing or undefined.
    """

    # 1. Validate the comparison
    # --------------------------
    if comparison["schema_version"] != "development-retrieval-comparison.v1":
        raise ValueError(
            "Unsupported comparison schema_version: "
            f"{comparison['schema_version']!r}. "
            "Expected 'development-retrieval-comparison.v1'."
        )

    if comparison["split"] != "development":
        raise ValueError(
            f"Invalid split: {comparison['split']!r}. Only the 'development' "
            "split is allowed for a development-only selection."
        )

    if comparison["row_count"] != 8:
        raise ValueError(
            f"Invalid row_count: {comparison['row_count']!r}. Expected 8 "
            f"rows (one per experiment), got {comparison['row_count']}."
        )

    rows = comparison["rows"]
    if len(rows) != 8:
        raise ValueError(
            f"Invalid number of comparison rows: {len(rows)}. Expected 8 "
            f"rows (one per experiment), got {len(rows)}."
        )

    actual_experiment_ids = tuple(row["experiment_id"] for row in rows)
    if actual_experiment_ids != EXPECTED_EXPERIMENT_IDS:
        raise ValueError(
            "Unexpected experiment_id set. Expected "
            f"{list(EXPECTED_EXPERIMENT_IDS)}, got {list(actual_experiment_ids)}."
        )

    # 2. Validate the human declaration
    # ---------------------------------
    if selected_experiment_id not in EXPECTED_EXPERIMENT_IDS:
        raise ValueError(
            f"Unknown selected_experiment_id: {selected_experiment_id!r}. "
            f"Expected one of {list(EXPECTED_EXPERIMENT_IDS)}."
        )

    validate_nonempty_string(rationale, "rationale")
    normalized_rationale = rationale.strip()

    # An undefined metric must never become a zero: it would silently change
    # the denominator of the evidence that supports the decision.
    for row in rows:
        validate_dict_fields(row["metrics"], METRIC_NAMES, "metric")
        for metric_name, metric_value in row["metrics"].items():
            if metric_value is None:
                raise ValueError(
                    f"Missing metric value for {metric_name!r} in experiment "
                    f"{row['experiment_id']!r}. Every metric must report a "
                    "numeric value."
                )

    # 3. Build the complete configuration
    # -----------------------------------
    # The strategy and the retrieval path of the selected row, plus the shared
    # settings: together they describe the configuration to be shipped.
    selected_row = next(
        row for row in rows if row["experiment_id"] == selected_experiment_id
    )
    selected_configuration = {
        "strategy": selected_row["strategy"],
        "retrieval_path": selected_row["retrieval_path"],
        **deepcopy(comparison["settings"]),
    }

    # 4. Keep the relevant evidence
    # -----------------------------
    # The selected row, copied, and only the controlled comparisons where the
    # selection was the CANDIDATE. The comparisons where it was the control
    # are evidence of something else, so they are not part of the decision.
    selected_evidence = deepcopy(selected_row)

    supporting_comparisons = [
        deepcopy(item)
        for item in comparison["controlled_comparisons"]
        if item["candidate_experiment_id"] == selected_experiment_id
    ]

    # 5. Declare the policy
    # ---------------------
    # The decision is human and explicit: there is no automatic ranking and no
    # composite score, because neither would be an objective formula.
    selection_policy = {
        "decision_type": "human-declared",
        "automatic_ranking": False,
        "composite_score": None,
    }

    # 6. Compute the fingerprint
    # --------------------------
    # The payload holds the experimental content of the decision, so the
    # timestamp is deliberately left out of it.
    fingerprint_payload = {
        "source_run_set_fingerprint": comparison["source_run_set_fingerprint"],
        "selection_scope": "development-only",
        "reserved_status": "locked-unseen",
        "selected_experiment_id": selected_experiment_id,
        "selected_configuration": selected_configuration,
        "selected_evidence": selected_evidence,
        "supporting_comparisons": supporting_comparisons,
        "selection_policy": selection_policy,
        "rationale": normalized_rationale,
    }

    return {
        "schema_version": "development-retrieval-selection.v1",
        "decided_at_utc": decided_at_utc,
        "selection_fingerprint": canonical_sha256(fingerprint_payload),
        **fingerprint_payload,
    }
