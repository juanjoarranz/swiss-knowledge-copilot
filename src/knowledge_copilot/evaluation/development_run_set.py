"""Build the validated set of reproducible development retrieval run records."""

from copy import deepcopy

from knowledge_copilot.evaluation.run_record import build_run_record
from knowledge_copilot.utils.fingerprint import canonical_sha256


def build_development_run_set(
    matrix_result: dict,
    run_contexts: dict[str, dict],
    *,
    created_at_utc: str,
) -> dict:
    """Return the eight validated and fingerprinted development run records.

    Args:
        matrix_result: Development matrix result holding the retrieval
            ``settings``, the ``golden_set_fingerprint`` and the per-experiment
            ``experiment_reports`` with their batch reports.
        run_contexts: Mapping of experiment id to the context captured during
            the run, providing ``input_fingerprints`` and ``timings_ms``.
        created_at_utc: ISO-8601 UTC timestamp stamped on every run record.

    Returns:
        A ``development-retrieval-run-set.v1`` dictionary containing the eight
        fingerprinted run records together with the aggregate
        ``run_set_fingerprint``.

    Raises:
        ValueError: If the split, the experiment count, the experiment ids, the
            run context ids, or the per-batch question ids do not match the
            expected development layout.
    """

    # Validations
    if matrix_result["split"] != "development":
        raise ValueError(
            "Expected matrix_result split 'development', "
            f"got {matrix_result['split']!r}."
        )

    if matrix_result["experiment_count"] != 8:
        raise ValueError(
            "Expected matrix_result experiment_count 8, "
            f"got {matrix_result['experiment_count']!r}."
        )

    experiment_ids = [
        experiment["experiment_id"]
        for experiment in matrix_result["experiment_reports"]
    ]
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
    if experiment_ids != expected_experiment_ids:
        raise ValueError(
            "Unexpected development experiment ids: "
            f"expected {expected_experiment_ids}, got {experiment_ids}."
        )

    run_contexts_ids = [id for id in run_contexts]
    if run_contexts_ids != expected_experiment_ids:
        missing_ids = sorted(set(expected_experiment_ids) - set(run_contexts_ids))
        extra_ids = sorted(set(run_contexts_ids) - set(expected_experiment_ids))
        raise ValueError(
            "Unexpected development run_contexts ids: "
            f"expected {expected_experiment_ids}, got {run_contexts_ids}. "
            f"Missing ids: {missing_ids}. Unexpected ids: {extra_ids}."
        )

    # Each batch report contains exactly these questions and in this order:
    #   seed-001 … seed-020
    #   dev-001  … dev-010
    expected_seeds = [f"seed-{i:03d}" for i in range(1, 21)]
    expected_devs = [f"dev-{i:03d}" for i in range(1, 11)]
    settings = matrix_result["settings"]
    records = []
    golden_set_fingerprint = matrix_result["golden_set_fingerprint"]
    for report in matrix_result["experiment_reports"]:
        experiment_id = report["experiment_id"]
        actual_seeds = []
        actual_devs = []
        for index, result in enumerate(report["batch_report"]["results"], start=1):
            if index <= 20:
                actual_seeds.append(result["id"])
            else:
                actual_devs.append(result["id"])

        if actual_seeds != expected_seeds:
            raise ValueError(
                f"Unexpected seed question ids for experiment {experiment_id!r}: "
                f"expected {expected_seeds}, got {actual_seeds}."
            )

        if actual_devs != expected_devs:
            raise ValueError(
                f"Unexpected dev question ids for experiment {experiment_id!r}: "
                f"expected {expected_devs}, got {actual_devs}."
            )

        context = run_contexts[experiment_id]
        input_fingerprints = {
            **context["input_fingerprints"],
            "golden_set": golden_set_fingerprint,
        }
        record = build_run_record(
            report["batch_report"],
            split="development",
            strategy=report["strategy"],
            retrieval_path=report["retrieval_path"],
            top_k=settings["metric_top_k"],
            settings=settings,
            input_fingerprints=input_fingerprints,
            timings_ms=context["timings_ms"],
            created_at_utc=created_at_utc,
        )

        records.append({"experiment_id": experiment_id, "record": record})

    run_set_fingerprint = canonical_sha256(
        {
            "split": "development",
            "golden_set_fingerprint": golden_set_fingerprint,
            "settings": settings,
            "run_fingerprints": [item["record"]["run_fingerprint"] for item in records],
        }
    )

    return {
        "schema_version": "development-retrieval-run-set.v1",
        "split": "development",
        "golden_set_fingerprint": golden_set_fingerprint,
        "settings": deepcopy(settings),
        "record_count": len(records),
        "run_set_fingerprint": run_set_fingerprint,
        "records": records,
    }
