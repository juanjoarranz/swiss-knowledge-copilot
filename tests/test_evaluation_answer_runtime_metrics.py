"""Check latency percentiles and attributed API costs for answer attempts."""

from knowledge_copilot.evaluation.answer_runtime_metrics import (
    summarize_answer_runtime,
)


def attempt(question_id, elapsed_ms, *, status="completed", entries=()):
    return {
        "question_id": question_id,
        "status": status,
        "elapsed_ms": elapsed_ms,
        "usage": {"records": list(entries)},
    }


def test_uses_nearest_rank_on_completed_attempts_and_lists_failure_latency():
    records = [attempt(f"dev-{index:03}", index * 100) for index in range(20, 0, -1)]
    records.insert(0, attempt("dev-failed", 3000, status="operational_failure"))

    result = summarize_answer_runtime(records)

    assert result["attempt_count"] == 21
    assert result["completed_count"] == 20
    assert result["p50_ms"] == 1000
    assert result["p95_ms"] == 1900
    assert result["failure_latencies"] == [
        {"question_id": "dev-failed", "elapsed_ms": 3000}
    ]


def test_includes_attributed_usage_on_failures_and_separates_estimates():
    records = [
        attempt(
            "dev-001",
            500,
            entries=[
                {
                    "operation": "embedding",
                    "cost_basis": "provider_tokens",
                    "cost_usd": "0.0001",
                },
                {
                    "operation": "generation",
                    "cost_basis": "provider_tokens",
                    "cost_usd": "0.0033",
                },
            ],
        ),
        attempt(
            "dev-002",
            700,
            status="operational_failure",
            entries=[
                {
                    "operation": "generation",
                    "cost_basis": "provider_tokens",
                    "cost_usd": "0.0006",
                },
                {
                    "operation": "generation",
                    "cost_basis": "upper_bound",
                    "cost_usd": "0.0015",
                },
            ],
        ),
    ]

    result = summarize_answer_runtime(records)

    assert result["observed_usd"] == "0.0040"
    assert result["mean_observed_usd_per_attempt"] == "0.0020"
    assert result["estimated_upper_bound_usd"] == "0.0015"
    assert result["p50_ms"] == result["p95_ms"] == 500


def test_failure_only_group_has_no_completed_percentiles():
    result = summarize_answer_runtime(
        [attempt("dev-001", 700, status="operational_failure")]
    )

    assert result["completed_count"] == 0
    assert result["p50_ms"] is None
    assert result["p95_ms"] is None
    assert result["mean_observed_usd_per_attempt"] == "0"


def test_empty_group_has_no_mean_cost_or_percentiles():
    assert summarize_answer_runtime([]) == {
        "attempt_count": 0,
        "completed_count": 0,
        "p50_ms": None,
        "p95_ms": None,
        "failure_latencies": [],
        "observed_usd": "0",
        "mean_observed_usd_per_attempt": None,
        "estimated_upper_bound_usd": "0",
    }
