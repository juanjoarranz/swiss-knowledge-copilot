from decimal import Decimal
from math import ceil


def summarize_answer_runtime(records: list[dict]) -> dict:
    """Summarize attempt latency and attributed API costs from result records.

    Args:
            records: Original attempt records loaded from ``*.result.json`` files,
                    containing ``question_id``, ``status``, ``elapsed_ms`` and API usage
                    entries in ``usage["records"]``. Costs are decimal strings.

    Returns:
            A dictionary with attempt and completion counts, nearest-rank p50/p95
            latencies for completed attempts, and operational-failure latencies in
            input order. Observed and upper-bound costs include every attempt and
            are returned as decimal strings. The observed mean uses all attempts
            as its denominator. Percentiles are None without completed attempts;
            the mean is None only when the input is empty.
    """
    completed_latencies = []
    failure_latencies = []
    observed_usd = Decimal(0)
    estimated_upper_bound_usd = Decimal(0)

    for record in records:
        if record["status"] == "completed":
            completed_latencies.append(record["elapsed_ms"])

        elif record["status"] == "operational_failure":
            failure_latencies.append(
                {
                    "question_id": record["question_id"],
                    "elapsed_ms": record["elapsed_ms"],
                }
            )

        # Failed attempts can still incur API costs before the failure occurs.
        for entry in record["usage"]["records"]:
            if entry["cost_basis"] == "provider_tokens":
                observed_usd += Decimal(entry["cost_usd"])

            elif entry["cost_basis"] == "upper_bound":
                estimated_upper_bound_usd += Decimal(entry["cost_usd"])

    completed_latencies.sort()
    completed_count = len(completed_latencies)
    attempt_count = len(records)

    # Nearest rank selects an actual sample rather than interpolating values.
    p50_ms = None
    p95_ms = None

    if completed_count:
        p50_ms = completed_latencies[ceil(0.50 * completed_count) - 1]
        p95_ms = completed_latencies[ceil(0.95 * completed_count) - 1]

    # Keep monetary arithmetic in Decimal until serializing the final values.
    mean_observed_usd_per_attempt = (
        str(observed_usd / attempt_count) if attempt_count else None
    )

    return {
        "attempt_count": attempt_count,
        "completed_count": completed_count,
        "p50_ms": p50_ms,
        "p95_ms": p95_ms,
        "failure_latencies": failure_latencies,
        "observed_usd": str(observed_usd),
        "mean_observed_usd_per_attempt": mean_observed_usd_per_attempt,
        "estimated_upper_bound_usd": str(estimated_upper_bound_usd),
    }
