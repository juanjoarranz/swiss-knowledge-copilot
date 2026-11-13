"""Compare the matched development retrieval runs without selecting a winner."""

from copy import deepcopy

METRIC_NAMES = (
    "locator_recall",
    "fact_recall",
    "fact_full_hit_rate",
    "locator_mrr",
)


def _validate_metric_names(group: dict, *, require_defined: bool = True) -> None:
    """Validate that a metric group holds the four required metrics.

    Args:
        group: The metric group to inspect.
        require_defined: When ``True`` (the default), a metric whose value is
            ``None`` is rejected: an undefined metric must never be turned into
            a zero, because that would silently change the denominator. When
            ``False``, a ``None`` value is accepted: it records a slice without
            eligible questions, whose denominators do not exist.

    Raises:
        ValueError: If a required metric is missing, or if it is undefined and
            ``require_defined`` is ``True``.
    """

    for metric in METRIC_NAMES:
        if metric not in group:
            raise ValueError(
                "Missing required metric in development metric group: "
                f"expected {metric!r} to be present, "
                f"required metrics are {list(METRIC_NAMES)!r}, "
                f"got {sorted(str(key) for key in group)!r}."
            )
        if require_defined and group[metric] is None:
            raise ValueError(
                "Undefined required metric in development metric group: "
                f"expected {metric!r} to be defined, "
                f"required metrics are {list(METRIC_NAMES)!r}, "
                f"got {group[metric]!r}. "
                "An undefined metric must not become a zero."
            )


def compare_development_run_set(run_set: dict) -> dict:
    """Return comparable rows and controlled deltas for the eight matched runs.

    The comparison is deliberately *controlled*: two variables are separated so
    that each delta attributes the difference to exactly one of them.

    - The **retrieval path** is compared against the BM25 baseline of the SAME
      fragmentation strategy, so the fragmentation is held fixed.
    - The **fragmentation strategy** is compared with the retrieval path held
      fixed, so only the way the corpus is split changes.

    Every metric is therefore read against an identical denominator. That is
    why the function validates the run set, the eight records and the
    denominators BEFORE deriving any delta: comparing runs with different
    denominators would produce a meaningless difference.

    The result exposes the eight rows, the ten controlled comparisons and the
    shared settings. It does not rank the experiments, does not build a
    composite score and does not select a winner: that decision belongs to a
    later step.

    Args:
        run_set: A ``development-retrieval-run-set.v1`` dictionary holding the
            eight fingerprinted run records, their shared ``settings``, the
            ``golden_set_fingerprint`` and the ``run_set_fingerprint``.

    Returns:
        A ``development-retrieval-comparison.v1`` dictionary with the eight
        comparable ``rows``, the ten ``controlled_comparisons``, the shared
        ``settings`` and the identity of the source run set. The rows keep the
        canonical order of the experiments: they are not sorted by score.

        The ``settings`` are the ones shared by the eight runs, copied so the
        comparison never shares mutable state with the run set. They are part
        of the payload because they characterize the comparison itself: the
        ``metric_top_k`` fixes the depth of every metric, and the remaining
        knobs (``branch_k``, ``rrf_rank_constant``) fix the behaviour of the
        retrieval paths being compared. A reader can therefore tell which
        configuration produced the deltas without going back to the run set.

    Raises:
        ValueError: If the run set is not a development run set of eight
            records, if a record does not match the run set, or if the eight
            runs do not share the same denominators and the same defined
            overall metrics.
    """

    # 1) Validate the run set
    if run_set["schema_version"] != "development-retrieval-run-set.v1":
        raise ValueError(
            "Unexpected development run set schema version: "
            f"expected 'development-retrieval-run-set.v1', "
            f"got {run_set['schema_version']!r}."
        )

    if run_set["split"] != "development":
        raise ValueError(
            "Unexpected split for development comparison: "
            f"expected 'development', got {run_set['split']!r}."
        )

    if run_set["record_count"] != 8:
        raise ValueError(
            "Unexpected development record count: "
            f"expected 8, got {run_set['record_count']!r}."
        )

    if len(run_set["records"]) != 8:
        raise ValueError(
            "Unexpected number of development records: "
            f"expected 8, got {len(run_set['records'])}."
        )

    expected_experiment_ids = [
        "development.a.bm25",
        "development.a.vector",
        "development.a.rrf",
        "development.a.reranked",
        "development.b.bm25",
        "development.b.vector",
        "development.b.rrf",
        "development.b.reranked",
    ]
    experiment_ids = [experiment["experiment_id"] for experiment in run_set["records"]]
    if experiment_ids != expected_experiment_ids:
        raise ValueError(
            "Unexpected development experiment ids: "
            f"expected {expected_experiment_ids}, got {experiment_ids}."
        )

    # Every record must match the run set:
    schema_set = "retrieval-evaluation-run.v1"
    split_set = "development"
    settings_set = run_set["settings"]
    rows = []
    for index, item in enumerate(run_set["records"], start=1):
        record = item["record"]
        experiment_id = item["experiment_id"]
        run = record["run"]
        if record["schema_version"] != schema_set:
            raise ValueError(
                "Unexpected development record schema version: "
                f"expected {schema_set!r}, got {record['schema_version']!r} "
                f"for experiment {experiment_id}."
            )

        split = run["split"]
        if split != split_set:
            raise ValueError(
                "Unexpected split for development record: "
                f"expected {split_set!r}, got {split} "
                f"for experiment {experiment_id}."
            )

        strategy = run["strategy"]
        retrieval_path = run["retrieval_path"]
        expected_experiment_id = f"{split}.{strategy}.{retrieval_path}"
        if expected_experiment_id != experiment_id:
            raise ValueError(
                "Inconsistent development experiment id: "
                f"expected {expected_experiment_id!r}, "
                f"got {experiment_id}."
            )

        if run["settings"] != settings_set:
            raise ValueError(
                "Unexpected settings for development record: "
                f"expected {settings_set!r}, got {run['settings']!r} "
                f"for experiment {experiment_id}."
            )

        if run["top_k"] != settings_set["metric_top_k"]:
            raise ValueError(
                "Unexpected top_k for development record: "
                f"expected {settings_set['metric_top_k']!r}, got {run['top_k']!r} "
                f"for experiment {experiment_id}."
            )

        if run["input_fingerprints"]["golden_set"] != run_set["golden_set_fingerprint"]:
            raise ValueError(
                "Unexpected golden set fingerprint for development record: "
                f"expected {run_set['golden_set_fingerprint']!r}, "
                f"got {record['run']['input_fingerprints']['golden_set']!r} "
                f"for experiment {experiment_id}."
            )

        # 2) Validate comparable denominators
        slices = run["slices"]
        slice_counts = {
            "overall": {
                "question_count": slices["overall"]["question_count"],
                "eligible_question_count": slices["overall"]["eligible_question_count"],
            },
            "by_language": {
                language: {
                    "question_count": value["question_count"],
                    "eligible_question_count": value["eligible_question_count"],
                }
                for language, value in slices["by_language"].items()
            },
            "by_category": {
                category: {
                    "question_count": value["question_count"],
                    "eligible_question_count": value["eligible_question_count"],
                }
                for category, value in slices["by_category"].items()
            },
        }
        if index == 1:
            base_slice_counts = slice_counts
        else:
            if slice_counts != base_slice_counts:
                raise ValueError(
                    "Inconsistent slice counts for development record: "
                    f"expected {base_slice_counts!r}, got {slice_counts!r} "
                    f"for experiment {experiment_id}."
                )

        if slices["overall"]["question_count"] != 30:
            raise ValueError(
                "Unexpected overall question count for development record: "
                f"expected 30, got {slices['overall']['question_count']!r} "
                f"for experiment {experiment_id}."
            )

        if (
            run["summary"]["eligible_question_count"]
            != slices["overall"]["eligible_question_count"]
        ):
            raise ValueError(
                "Unexpected eligible question count for development record: "
                f"expected {slices['overall']['eligible_question_count']!r}, "
                f"got {run['summary']['eligible_question_count']!r} "
                f"for experiment {experiment_id}."
            )

        # The four overall metrics must be DEFINED: an undefined metric is
        # rejected instead of being turned into a zero, which would silently
        # change the denominator of the comparison.
        _validate_metric_names(run["summary"])
        _validate_metric_names(slices["overall"])
        # The language and category cuts MAY hold undefined metrics: a cut
        # without eligible questions (`ambiguous`, `unsupported`,
        # `out-of-domain`) has a zero denominator and no rate at all. That is not
        # an undefined metric, it is a cut without eligible questions, so only
        # the presence of the four keys is checked here.
        [
            _validate_metric_names(language_values, require_defined=False)
            for language_values in slices["by_language"].values()
        ]
        [
            _validate_metric_names(category_values, require_defined=False)
            for category_values in slices["by_category"].values()
        ]

        # 3) Build the eight rows
        rows.append(
            {
                "experiment_id": experiment_id,
                "strategy": run["strategy"],
                "retrieval_path": run["retrieval_path"],
                "run_fingerprint": record["run_fingerprint"],
                "question_count": slices["overall"]["question_count"],
                "eligible_question_count": run["summary"]["eligible_question_count"],
                "metrics": {
                    "locator_recall": run["summary"]["locator_recall"],
                    "fact_recall": run["summary"]["fact_recall"],
                    "fact_full_hit_rate": run["summary"]["fact_full_hit_rate"],
                    "locator_mrr": run["summary"]["locator_mrr"],
                },
                "timings_ms": deepcopy(run["timings_ms"]),
                "by_language": deepcopy(slices["by_language"]),
                "by_category": deepcopy(slices["by_category"]),
            }
        )

    # 4) Compare the retrieval paths against BM25
    # -----------------------------
    controlled_comparisons = []

    def _select_row(experiment_id):
        return next(row for row in rows if row["experiment_id"] == experiment_id)

    def _compare(candidate_id, control_id, comparison_kind) -> dict:
        candidate_row = _select_row(candidate_id)
        control_row = _select_row(control_id)

        return {
            "comparison_kind": comparison_kind,
            "control_experiment_id": control_id,
            "candidate_experiment_id": candidate_id,
            "metric_deltas": {
                metric_name: candidate_row["metrics"][metric_name]
                - control_row["metrics"][metric_name]
                for metric_name in METRIC_NAMES
            },
        }

    # A/vector − A/BM25
    controlled_comparisons.append(
        _compare(
            candidate_id="development.a.vector",
            control_id="development.a.bm25",
            comparison_kind="retrieval_path_vs_matched_bm25",
        )
    )

    # A/RRF − A/BM25
    controlled_comparisons.append(
        _compare(
            candidate_id="development.a.rrf",
            control_id="development.a.bm25",
            comparison_kind="retrieval_path_vs_matched_bm25",
        )
    )

    # A/reranked − A/BM25
    controlled_comparisons.append(
        _compare(
            candidate_id="development.a.reranked",
            control_id="development.a.bm25",
            comparison_kind="retrieval_path_vs_matched_bm25",
        )
    )

    # B/vector   − B/BM25
    controlled_comparisons.append(
        _compare(
            candidate_id="development.b.vector",
            control_id="development.b.bm25",
            comparison_kind="retrieval_path_vs_matched_bm25",
        )
    )

    # B/RRF      − B/BM25
    controlled_comparisons.append(
        _compare(
            candidate_id="development.b.rrf",
            control_id="development.b.bm25",
            comparison_kind="retrieval_path_vs_matched_bm25",
        )
    )

    # B/reranked − B/BM25
    controlled_comparisons.append(
        _compare(
            candidate_id="development.b.reranked",
            control_id="development.b.bm25",
            comparison_kind="retrieval_path_vs_matched_bm25",
        )
    )

    # 5) Compare the fragmentation strategies
    # ---------------------------
    # B/BM25     − A/BM25
    controlled_comparisons.append(
        _compare(
            candidate_id="development.b.bm25",
            control_id="development.a.bm25",
            comparison_kind="fragmentation_b_vs_a",
        )
    )

    # B/vector   − A/vector
    controlled_comparisons.append(
        _compare(
            candidate_id="development.b.vector",
            control_id="development.a.vector",
            comparison_kind="fragmentation_b_vs_a",
        )
    )

    # B/RRF      − A/RRF
    controlled_comparisons.append(
        _compare(
            candidate_id="development.b.rrf",
            control_id="development.a.rrf",
            comparison_kind="fragmentation_b_vs_a",
        )
    )

    # B/reranked − A/reranked
    controlled_comparisons.append(
        _compare(
            candidate_id="development.b.reranked",
            control_id="development.a.reranked",
            comparison_kind="fragmentation_b_vs_a",
        )
    )

    return {
        "schema_version": "development-retrieval-comparison.v1",
        "source_run_set_fingerprint": run_set["run_set_fingerprint"],
        "split": "development",
        "metric_top_k": run_set["settings"]["metric_top_k"],
        "row_count": len(rows),
        "rows": rows,
        "controlled_comparisons": controlled_comparisons,
        "settings": deepcopy(run_set["settings"]),
    }
