"""Check assembly of the reproducible development retrieval run set."""

from copy import deepcopy

import pytest

from knowledge_copilot.evaluation.development_run_set import (
    build_development_run_set,
)

EXPERIMENT_IDS = [
    "development.a.bm25",
    "development.a.vector",
    "development.a.rrf",
    "development.a.reranked",
    "development.b.bm25",
    "development.b.vector",
    "development.b.rrf",
    "development.b.reranked",
]
QUESTION_IDS = [
    *(f"seed-{index:03d}" for index in range(1, 21)),
    *(f"dev-{index:03d}" for index in range(1, 11)),
]
SETTINGS = {
    "metric_top_k": 5,
    "branch_k": 20,
    "rrf_rank_constant": 60,
}


def matrix_result() -> dict:
    reports = []
    for experiment_id in EXPERIMENT_IDS:
        _, strategy, retrieval_path = experiment_id.split(".")
        reports.append(
            {
                "experiment_id": experiment_id,
                "strategy": strategy,
                "retrieval_path": retrieval_path,
                "batch_report": {
                    "results": [
                        {
                            "id": question_id,
                            "metrics": {"locator_recall": 1.0},
                        }
                        for question_id in QUESTION_IDS
                    ],
                    "summary": {"eligible_question_count": 30},
                    "slices": {"overall": {"question_count": 30}},
                },
            }
        )
    return {
        "split": "development",
        "golden_set_fingerprint": "frozen-golden-fingerprint",
        "settings": deepcopy(SETTINGS),
        "experiment_count": 8,
        "experiment_reports": reports,
    }


def run_contexts() -> dict[str, dict]:
    return {
        experiment_id: {
            "input_fingerprints": {
                "retrieval_units": f"units-{experiment_id.split('.')[1]}",
                "keyword_index": "keyword-index-v1",
                "vector_index": "vector-index-v1",
            },
            "timings_ms": {"total": float(index)},
        }
        for index, experiment_id in enumerate(EXPERIMENT_IDS, start=1)
    }


def build(**overrides) -> dict:
    arguments = {
        "matrix_result": matrix_result(),
        "run_contexts": run_contexts(),
        "created_at_utc": "2026-11-05T10:00:00+00:00",
    }
    arguments.update(overrides)
    return build_development_run_set(**arguments)


def test_builds_eight_ordered_records_with_complete_reproducibility_context():
    run_set = build()

    assert run_set["schema_version"] == "development-retrieval-run-set.v1"
    assert run_set["split"] == "development"
    assert run_set["golden_set_fingerprint"] == "frozen-golden-fingerprint"
    assert run_set["settings"] == SETTINGS
    assert run_set["record_count"] == 8
    assert len(run_set["run_set_fingerprint"]) == 64
    assert [item["experiment_id"] for item in run_set["records"]] == EXPERIMENT_IDS

    first = run_set["records"][0]["record"]
    assert first["schema_version"] == "retrieval-evaluation-run.v1"
    assert first["created_at_utc"] == "2026-11-05T10:00:00+00:00"
    assert first["run"]["split"] == "development"
    assert first["run"]["strategy"] == "a"
    assert first["run"]["retrieval_path"] == "bm25"
    assert first["run"]["top_k"] == 5
    assert first["run"]["settings"] == SETTINGS
    assert first["run"]["input_fingerprints"] == {
        "golden_set": "frozen-golden-fingerprint",
        "retrieval_units": "units-a",
        "keyword_index": "keyword-index-v1",
        "vector_index": "vector-index-v1",
    }
    assert first["run"]["timings_ms"] == {"total": 1.0}
    assert [result["id"] for result in first["run"]["results"]] == QUESTION_IDS


def test_timestamps_do_not_change_run_or_run_set_fingerprints():
    first = build(created_at_utc="2026-11-05T10:00:00+00:00")
    second = build(created_at_utc="2026-11-05T11:00:00+00:00")

    assert first["run_set_fingerprint"] == second["run_set_fingerprint"]
    assert [item["record"]["run_fingerprint"] for item in first["records"]] == [
        item["record"]["run_fingerprint"] for item in second["records"]
    ]


def test_settings_are_fingerprinted_at_run_and_run_set_level():
    original = build()
    changed_matrix = matrix_result()
    changed_matrix["settings"]["branch_k"] = 30
    changed = build(matrix_result=changed_matrix)

    assert original["run_set_fingerprint"] != changed["run_set_fingerprint"]
    assert original["records"][0]["record"]["run_fingerprint"] != (
        changed["records"][0]["record"]["run_fingerprint"]
    )


@pytest.mark.parametrize(
    "mutate",
    [
        lambda result: result.__setitem__("split", "reserved"),
        lambda result: result.__setitem__("experiment_count", 7),
        lambda result: result["experiment_reports"].pop(),
        lambda result: result["experiment_reports"].reverse(),
        lambda result: result["experiment_reports"][1].__setitem__(
            "experiment_id", "development.a.bm25"
        ),
    ],
)
def test_rejects_an_incomplete_misordered_or_duplicated_matrix_result(mutate):
    result = matrix_result()
    mutate(result)

    with pytest.raises(ValueError):
        build(matrix_result=result)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda contexts: contexts.pop("development.b.reranked"),
        lambda contexts: contexts.__setitem__("unexpected", {}),
    ],
)
def test_requires_exactly_one_context_for_every_experiment(mutate):
    contexts = run_contexts()
    mutate(contexts)

    with pytest.raises(ValueError):
        build(run_contexts=contexts)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda result: result["experiment_reports"][0]["batch_report"][
            "results"
        ].pop(),
        lambda result: result["experiment_reports"][0]["batch_report"][
            "results"
        ].reverse(),
        lambda result: result["experiment_reports"][0]["batch_report"][
            "results"
        ][0].__setitem__("id", "reserved-001"),
    ],
)
def test_requires_the_same_frozen_thirty_questions_in_every_report(mutate):
    result = matrix_result()
    mutate(result)

    with pytest.raises(ValueError):
        build(matrix_result=result)


def test_inputs_and_returned_records_do_not_share_mutable_state():
    result = matrix_result()
    contexts = run_contexts()
    result_before = deepcopy(result)
    contexts_before = deepcopy(contexts)

    run_set = build(matrix_result=result, run_contexts=contexts)
    run_set["settings"]["branch_k"] = 999
    run_set["records"][0]["record"]["run"]["results"].clear()

    assert result == result_before
    assert contexts == contexts_before
