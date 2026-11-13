"""Check creation of the frozen reserved retrieval run set."""

from copy import deepcopy

import pytest

from knowledge_copilot.evaluation.reserved_run_set import build_reserved_run_set
from knowledge_copilot.utils.fingerprint import canonical_sha256


def execution_result() -> dict:
    runs = []
    for run_id, strategy, retrieval_path, role in (
        ("reserved.a.reranked", "a", "reranked", "selected"),
        (
            "reserved.a.bm25",
            "a",
            "bm25",
            "matched_keyword_comparator",
        ),
    ):
        runs.append(
            {
                "run_id": run_id,
                "strategy": strategy,
                "retrieval_path": retrieval_path,
                "settings": {
                    "metric_top_k": 5,
                    "branch_k": 20,
                    "rrf_rank_constant": 60,
                },
                "roles": [role],
                "batch_result": {
                    "results": [
                        {"id": f"reserved-{index:03d}", "metrics": {}}
                        for index in range(1, 21)
                    ],
                    "summary": {"question_count": 20},
                    "slices": {},
                },
            }
        )
    return {
        "split": "reserved",
        "plan_fingerprint": "reserved-plan-fingerprint",
        "golden_set_fingerprint": "frozen-golden-fingerprint",
        "run_count": 2,
        "run_results": runs,
    }


def run_contexts() -> dict:
    return {
        run_id: {
            "input_fingerprints": {
                "corpus": f"corpus-fingerprint-{index}",
                "query_vectors": "query-vectors-fingerprint",
            },
            "timings_ms": {"total": 1250.0 + index},
        }
        for index, run_id in enumerate(
            ("reserved.a.reranked", "reserved.a.bm25"), start=1
        )
    }


def test_builds_two_fingerprinted_records_for_the_reserved_execution():
    execution = execution_result()
    contexts = run_contexts()

    run_set = build_reserved_run_set(
        execution,
        contexts,
        created_at_utc="2026-11-08T12:00:00Z",
    )

    assert run_set["schema_version"] == "reserved-retrieval-run-set.v1"
    assert run_set["split"] == "reserved"
    assert run_set["plan_fingerprint"] == execution["plan_fingerprint"]
    assert run_set["golden_set_fingerprint"] == execution["golden_set_fingerprint"]
    assert run_set["record_count"] == 2
    assert len(run_set["run_set_fingerprint"]) == 64
    assert [item["run_id"] for item in run_set["records"]] == [
        "reserved.a.reranked",
        "reserved.a.bm25",
    ]
    for item in run_set["records"]:
        record = item["record"]
        assert record["schema_version"] == "retrieval-evaluation-run.v1"
        assert record["created_at_utc"] == "2026-11-08T12:00:00Z"
        assert len(record["run_fingerprint"]) == 64
        assert record["run"]["split"] == "reserved"
        assert len(record["run"]["results"]) == 20
        assert record["run"]["input_fingerprints"]["plan"] == (
            execution["plan_fingerprint"]
        )
        assert record["run"]["input_fingerprints"]["golden_set"] == (
            execution["golden_set_fingerprint"]
        )

    expected_fingerprint = canonical_sha256(
        {
            "split": "reserved",
            "plan_fingerprint": execution["plan_fingerprint"],
            "golden_set_fingerprint": execution["golden_set_fingerprint"],
            "run_fingerprints": [
                item["record"]["run_fingerprint"] for item in run_set["records"]
            ],
        }
    )
    assert run_set["run_set_fingerprint"] == expected_fingerprint


@pytest.mark.parametrize(
    "mutation",
    [
        lambda result, contexts: result.__setitem__("split", "development"),
        lambda result, contexts: result.__setitem__("run_count", 1),
        lambda result, contexts: result["run_results"][1].__setitem__(
            "run_id", "reserved.a.reranked"
        ),
        lambda result, contexts: contexts.pop("reserved.a.bm25"),
        lambda result, contexts: result["run_results"][0]["batch_result"][
            "results"
        ].pop(),
        lambda result, contexts: result["run_results"][0]["batch_result"][
            "results"
        ][0].__setitem__("id", "seed-001"),
    ],
)
def test_rejects_incomplete_or_inconsistent_reserved_execution(mutation):
    result = execution_result()
    contexts = run_contexts()
    mutation(result, contexts)

    with pytest.raises((KeyError, ValueError)):
        build_reserved_run_set(
            result,
            contexts,
            created_at_utc="2026-11-08T12:00:00Z",
        )


def test_timestamps_do_not_change_run_or_run_set_fingerprints():
    first = build_reserved_run_set(
        execution_result(),
        run_contexts(),
        created_at_utc="2026-11-08T12:00:00Z",
    )
    second = build_reserved_run_set(
        execution_result(),
        run_contexts(),
        created_at_utc="2026-11-09T12:00:00Z",
    )

    assert first["run_set_fingerprint"] == second["run_set_fingerprint"]
    assert [
        item["record"]["run_fingerprint"] for item in first["records"]
    ] == [item["record"]["run_fingerprint"] for item in second["records"]]


def test_builder_does_not_mutate_execution_results_or_contexts():
    result = execution_result()
    contexts = run_contexts()
    original_result = deepcopy(result)
    original_contexts = deepcopy(contexts)

    build_reserved_run_set(
        result,
        contexts,
        created_at_utc="2026-11-08T12:00:00Z",
    )

    assert result == original_result
    assert contexts == original_contexts
