from knowledge_copilot.evaluation.run_record import build_run_record
from knowledge_copilot.utils.fingerprint import canonical_sha256


def build_reserved_run_set(
    execution_result: dict,
    run_contexts: dict[str, dict],
    *,
    created_at_utc: str,
) -> dict:
    """Return versioned reserved run records and their aggregate fingerprint.

    Args:
        execution_result: Reserved execution with per-run batch results,
            settings, and the frozen plan and Golden Set fingerprints.
        run_contexts: Mapping of run id to ``input_fingerprints`` and
            ``timings_ms`` captured during execution.
        created_at_utc: ISO-8601 UTC timestamp stamped on every run record.

    Returns:
        A ``reserved-retrieval-run-set.v1`` dictionary containing records in
        execution order and their aggregate ``run_set_fingerprint``.

    Raises:
        ValueError: If the split is not reserved, the run count or unique ids
            are inconsistent, or a batch has an incorrect question roster.
        KeyError: If a run has no corresponding context.
    """
    split = execution_result["split"]
    if split != "reserved":
        raise ValueError(f"Expected split 'reserved', got {split!r}.")

    run_results = execution_result["run_results"]
    run_ids = [result["run_id"] for result in run_results]
    run_count = execution_result["run_count"]
    if run_count != len(run_results) or run_count != len(set(run_ids)):
        raise ValueError(
            f"Run count {run_count!r} must match the result count "
            f"{len(run_results)} and unique run id count {len(set(run_ids))}."
        )

    expected_question_ids = [f"reserved-{index:03d}" for index in range(1, 21)]
    for result in run_results:
        run_id = result["run_id"]
        if run_id not in run_contexts:
            raise KeyError(run_id)
        question_ids = [
            question["id"] for question in result["batch_result"]["results"]
        ]
        if question_ids != expected_question_ids:
            raise ValueError(
                f"Unexpected reserved question ids for run {run_id!r}: "
                f"expected {expected_question_ids}, got {question_ids}."
            )

    plan_fingerprint = execution_result["plan_fingerprint"]
    golden_set_fingerprint = execution_result["golden_set_fingerprint"]
    records = []
    for result in run_results:
        run_id = result["run_id"]
        context = run_contexts[run_id]
        settings = result["settings"]
        record = build_run_record(
            result["batch_result"],
            split=split,
            strategy=result["strategy"],
            retrieval_path=result["retrieval_path"],
            top_k=settings["metric_top_k"],
            input_fingerprints={
                **context["input_fingerprints"],
                "plan": plan_fingerprint,
                "golden_set": golden_set_fingerprint,
            },
            timings_ms=context["timings_ms"],
            created_at_utc=created_at_utc,
            settings=settings,
        )
        records.append({"run_id": run_id, "record": record})

    run_set_fingerprint = canonical_sha256(
        {
            "split": split,
            "plan_fingerprint": plan_fingerprint,
            "golden_set_fingerprint": golden_set_fingerprint,
            "run_fingerprints": [item["record"]["run_fingerprint"] for item in records],
        }
    )
    return {
        "schema_version": "reserved-retrieval-run-set.v1",
        "split": split,
        "plan_fingerprint": plan_fingerprint,
        "golden_set_fingerprint": golden_set_fingerprint,
        "record_count": len(records),
        "run_set_fingerprint": run_set_fingerprint,
        "records": records,
    }
