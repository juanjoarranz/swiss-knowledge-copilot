from copy import deepcopy
from math import isfinite

METRIC_NAMES = (
    "locator_recall",
    "fact_recall",
    "fact_full_hit_rate",
    "locator_mrr",
)
RUN_IDS = ("reserved.a.reranked", "reserved.a.bm25")


def _mapping(value: object, label: str) -> dict:
    if not isinstance(value, dict):
        raise ValueError(  # noqa: TRY004
            f"Expected a dictionary for {label}, got {value!r}."
        )
    return value


def _fingerprint(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected a nonempty fingerprint for {label}.")
    return value


def _validate_metrics(group: dict, label: str, *, require_defined: bool) -> None:
    for name in METRIC_NAMES:
        if name not in group:
            raise ValueError(f"Missing required metric {name!r} in {label}.")
        value = group[name]
        if value is None and not require_defined:
            continue
        # Python treats bool as numeric, but booleans and non-finite values are not scores.
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not isfinite(value)
        ):
            raise ValueError(f"Expected a defined numeric metric {name!r} in {label}.")


def _group_counts(value: object, label: str, *, overall: bool = False) -> dict:
    group = _mapping(value, label)
    counts = {}
    for name in ("question_count", "eligible_question_count"):
        count = group.get(name)
        if type(count) is not int or count < 0:
            raise ValueError(f"Expected a nonnegative integer {name} in {label}.")
        counts[name] = count
    if counts["eligible_question_count"] > counts["question_count"]:
        raise ValueError(f"Eligible question count exceeds question count in {label}.")
    # Overall deltas need defined metrics; an empty slice may retain None, never zero-fill.
    _validate_metrics(
        group,
        label,
        require_defined=overall or counts["eligible_question_count"] > 0,
    )
    return counts


def compare_reserved_run_set(run_set: dict) -> dict:
    """Return reserved retrieval rows and candidate-minus-control deltas.

    Args:
            run_set: The two records in a ``reserved-retrieval-run-set.v1`` payload.

    Returns:
            A ``reserved-retrieval-comparison.v1`` payload with ordered rows and
            the A/Reranked minus A/BM25 comparison, without selecting a winner.

    Raises:
            ValueError: If the records do not share identities, configuration,
                    denominators, or defined overall metrics.
    """
    run_set = _mapping(run_set, "reserved run set")
    if run_set.get("schema_version") != "reserved-retrieval-run-set.v1":
        raise ValueError("Expected reserved-retrieval-run-set.v1 schema.")
    if run_set.get("split") != "reserved":
        raise ValueError("Expected reserved split for comparison.")
    records = run_set.get("records")
    if (
        run_set.get("record_count") != 2
        or not isinstance(records, list)
        or len(records) != 2
    ):
        raise ValueError("Expected exactly two reserved records.")

    # Keep the declared candidate/control order rather than sorting runs by score.
    ids = tuple(_mapping(item, "record item").get("run_id") for item in records)
    if ids != RUN_IDS:
        raise ValueError(
            f"Expected reserved run ids in order {RUN_IDS!r}, got {ids!r}."
        )

    source_fingerprint = _fingerprint(
        run_set.get("run_set_fingerprint"), "reserved run set"
    )
    expected_fingerprints = {
        "plan": _fingerprint(run_set.get("plan_fingerprint"), "reserved plan"),
        "golden_set": _fingerprint(run_set.get("golden_set_fingerprint"), "Golden Set"),
    }
    rows = []
    shared_settings = None
    shared_counts = None
    for item in run_set["records"]:
        run_id = item["run_id"]
        record = _mapping(item.get("record"), run_id)
        if record.get("schema_version") != "retrieval-evaluation-run.v1":
            raise ValueError(f"Unexpected record schema for {run_id}.")
        _fingerprint(record.get("run_fingerprint"), run_id)
        run = _mapping(record.get("run"), f"run {run_id}")
        if (
            run.get("split") != "reserved"
            or run.get("strategy") != "a"
            or run.get("retrieval_path") != run_id.rsplit(".", 1)[1]
        ):
            raise ValueError(f"Inconsistent reserved run identity for {run_id}.")

        # Both records must reference the source run set's frozen plan and Golden Set.
        fingerprints = _mapping(run.get("input_fingerprints"), f"inputs for {run_id}")
        for name, expected in expected_fingerprints.items():
            if fingerprints.get(name) != expected:
                raise ValueError(f"Mismatched {name} fingerprint for {run_id}.")
        settings = _mapping(run.get("settings"), f"settings for {run_id}")

        metric_top_k = settings.get("metric_top_k")
        if type(metric_top_k) is not int or metric_top_k < 1:
            raise ValueError(f"Expected positive integer metric_top_k for {run_id}.")
        if type(run.get("top_k")) is not int or run["top_k"] != metric_top_k:
            raise ValueError(f"top_k must match metric_top_k for {run_id}.")

        # Hold every shared setting fixed, not just the metric depth: only the path varies.
        if shared_settings is None:
            shared_settings = settings
        elif settings != shared_settings:
            raise ValueError(f"Mismatched reserved settings for {run_id}.")

        slices = _mapping(run.get("slices"), f"slices for {run_id}")

        # Compare denominators and slice labels, not scores, which may legitimately differ.
        counts = {
            "overall": _group_counts(slices.get("overall"), "overall", overall=True)
        }
        for cut in ("by_language", "by_category"):
            groups = _mapping(slices.get(cut), f"{cut} for {run_id}")
            counts[cut] = {
                label: _group_counts(group, f"{cut}.{label}")
                for label, group in groups.items()
            }
        if counts["overall"]["question_count"] != 20:
            raise ValueError(f"Expected 20 reserved questions for {run_id}.")
        if shared_counts is None:
            shared_counts = counts
        elif counts != shared_counts:
            raise ValueError(f"Mismatched reserved slice denominators for {run_id}.")

        # Summary and overall duplicate the same aggregates and must not contradict each other.
        summary = _mapping(run.get("summary"), f"summary for {run_id}")
        if (
            summary.get("eligible_question_count")
            != counts["overall"]["eligible_question_count"]
        ):
            raise ValueError(
                f"Summary and overall eligible denominators differ for {run_id}."
            )
        _validate_metrics(summary, f"summary for {run_id}", require_defined=True)
        if any(summary[name] != slices["overall"][name] for name in METRIC_NAMES):
            raise ValueError(f"Summary and overall metrics differ for {run_id}.")
        timings = _mapping(run.get("timings_ms"), f"timings for {run_id}")

        # Copy nested report data so inspecting or editing rows cannot mutate the source.
        rows.append(
            {
                "run_id": item["run_id"],
                "strategy": run["strategy"],
                "retrieval_path": run["retrieval_path"],
                "run_fingerprint": record["run_fingerprint"],
                "question_count": slices["overall"]["question_count"],
                "eligible_question_count": run["summary"]["eligible_question_count"],
                "metrics": {name: run["summary"][name] for name in METRIC_NAMES},
                "timings_ms": deepcopy(timings),
                "by_language": deepcopy(slices["by_language"]),
                "by_category": deepcopy(slices["by_category"]),
            }
        )

    # Positive deltas favor Reranked; this reports evidence without revising the selection.
    candidate, control = rows
    return {
        "schema_version": "reserved-retrieval-comparison.v1",
        "source_run_set_fingerprint": source_fingerprint,
        "split": "reserved",
        "metric_top_k": shared_settings["metric_top_k"],
        "settings": deepcopy(shared_settings),
        "row_count": len(rows),
        "rows": rows,
        "comparisons": [
            {
                "control_run_id": control["run_id"],
                "candidate_run_id": candidate["run_id"],
                "metric_deltas": {
                    name: candidate["metrics"][name] - control["metrics"][name]
                    for name in METRIC_NAMES
                },
            }
        ],
    }
