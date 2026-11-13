"""Check execution of the development matrix through the retrieval adapter."""

from copy import deepcopy

import pytest

from knowledge_copilot.evaluation.development_execution import (
    execute_development_retrieval_matrix,
)
from knowledge_copilot.evaluation.experiment_matrix import (
    build_development_experiment_matrix,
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


def questions() -> list[dict]:
    ids = [
        *(f"seed-{index:03d}" for index in range(1, 21)),
        *(f"dev-{index:03d}" for index in range(1, 11)),
    ]
    return [
        {
            "id": question_id,
            "question": f"Find evidence for {question_id}",
            "language": "en",
            "category": "answerable",
            "required_facts": [
                {
                    "id": f"{question_id}-f1",
                    "text": "Synthetic fact",
                    "evidence": [
                        {
                            "source_unit_id": "source-1",
                            "locator": "demo#right",
                            "char_start": 0,
                            "char_end": 8,
                            "quote": "evidence",
                        }
                    ],
                }
            ],
        }
        for question_id in ids
    ]


def prepared_inputs() -> dict:
    rows = questions()
    return {
        "split": "development",
        "golden_set_fingerprint": "golden-fingerprint",
        "question_count": 30,
        "questions": rows,
        "embedding": {"model": "text-embedding-3-small", "dimensions": 2},
        "query_embedding_cache_keys": {
            row["id"]: f"cache-key-{row['id']}" for row in rows
        },
        "query_vectors": {
            row["id"]: [float(index), 0.0] for index, row in enumerate(rows, start=1)
        },
        "missing_question_ids": [],
    }


def candidate(strategy: str) -> dict:
    return {
        "retrieval_id": f"{strategy}-right",
        "source_unit_id": "source-1",
        "locator": "demo#right",
        "doc_id": "demo",
        "language": "en",
        "text": "evidence",
        "char_start": 0,
        "char_end": 8,
        "score": 1.0,
    }


def resources() -> dict:
    return {
        strategy: {
            "rows": [candidate(strategy)],
            "keyword_index": object(),
            "vector_index": object(),
            "input_manifest": {
                "schema_version": "vector-inputs.v1",
                "strategy": strategy,
            },
        }
        for strategy in ("a", "b")
    }


class StepClock:
    def __init__(self):
        self.value = 0.0

    def __call__(self):
        current = self.value
        self.value += 0.01
        return current


def execute(**overrides):
    calls = []

    def rerank_operation(*args, **kwargs):
        return []

    def retrieve(question, rows, **options):
        calls.append(
            {
                "question": question,
                "rows": rows,
                **options,
            }
        )
        strategy = rows[0]["retrieval_id"].split("-", 1)[0]
        return {
            "candidates": [candidate(strategy)],
            "eligible_count": len(rows),
        }

    arguments = {
        "matrix": build_development_experiment_matrix(),
        "prepared_inputs": prepared_inputs(),
        "resources_by_strategy": resources(),
        "rerank": rerank_operation,
        "reranker_config": {
            "schema_version": "reranker.v1",
            "model_id": "synthetic-reranker",
            "revision": "a" * 40,
        },
        "retrieve": retrieve,
        "clock": StepClock(),
    }
    arguments.update(overrides)
    result = execute_development_retrieval_matrix(**arguments)
    return result, calls, rerank_operation


def test_executes_all_eight_experiments_over_the_same_thirty_questions():
    execution, calls, rerank_operation = execute()

    assert len(calls) == 240
    assert execution["matrix_result"]["experiment_count"] == 8
    assert [
        report["experiment_id"]
        for report in execution["matrix_result"]["experiment_reports"]
    ] == EXPERIMENT_IDS
    assert all(
        len(report["batch_report"]["results"]) == 30
        for report in execution["matrix_result"]["experiment_reports"]
    )
    assert all(
        report["batch_report"]["summary"]["eligible_question_count"] == 30
        for report in execution["matrix_result"]["experiment_reports"]
    )
    assert all(
        report["batch_report"]["summary"]["fact_full_hit_rate"] == 1.0
        for report in execution["matrix_result"]["experiment_reports"]
    )

    for index, call in enumerate(calls):
        experiment_index = index // 30
        _, strategy, retrieval_path = EXPERIMENT_IDS[experiment_index].split(".")
        assert call["rows"][0]["retrieval_id"].startswith(f"{strategy}-")
        assert call["retrieval_path"] == retrieval_path
        assert call["branch_k"] == 20
        assert call["rrf_rank_constant"] == 60
        assert call["doc_id"] is None
        assert call["source_language"] is None
        assert call["publisher"] is None
        if retrieval_path == "bm25":
            assert call["query_embedding"] is None
        else:
            question_number = index % 30 + 1
            assert call["query_embedding"] == [float(question_number), 0.0]
        if retrieval_path == "reranked":
            assert call["rerank"] is rerank_operation
        else:
            assert call["rerank"] is None


def test_preserves_raw_candidates_alongside_fact_level_evaluation():
    execution, _, _ = execute()
    result = execution["matrix_result"]["experiment_reports"][0]["batch_report"][
        "results"
    ][0]

    assert result["id"] == "seed-001"
    assert result["locator_ranks"] == {"demo#right": 1}
    assert result["fact_ranks"] == {"seed-001-f1": 1}
    assert result["metrics"]["fact_recall"] == 1.0
    assert result["eligible_count"] == 1
    assert result["retrieved_candidates"] == [candidate("a")]


def test_returns_one_fingerprinted_context_and_elapsed_time_per_experiment():
    execution, _, _ = execute()
    contexts = execution["run_contexts"]

    assert list(contexts) == EXPERIMENT_IDS
    assert all(
        context["timings_ms"]["total"] == pytest.approx(10.0)
        for context in contexts.values()
    )
    assert all(
        len(context["input_fingerprints"]["retrieval_inputs"]) == 64
        for context in contexts.values()
    )
    assert all(
        len(context["input_fingerprints"]["query_embedding_cache_keys"]) == 64
        for context in contexts.values()
    )
    assert (
        contexts["development.a.bm25"]["input_fingerprints"]["retrieval_inputs"]
        != contexts["development.b.bm25"]["input_fingerprints"]["retrieval_inputs"]
    )
    assert "reranker_config" not in contexts["development.a.rrf"]["input_fingerprints"]
    assert (
        len(contexts["development.a.reranked"]["input_fingerprints"]["reranker_config"])
        == 64
    )


def test_matrix_settings_are_forwarded_instead_of_falling_back_to_defaults():
    matrix = build_development_experiment_matrix(
        metric_top_k=1,
        branch_k=7,
        rrf_rank_constant=80,
    )
    _, calls, _ = execute(matrix=matrix)

    assert all(call["branch_k"] == 7 for call in calls)
    assert all(call["rrf_rank_constant"] == 80 for call in calls)


@pytest.mark.parametrize(
    "invalid_resources",
    [
        {"a": resources()["a"]},
        {"a": resources()["a"], "b": resources()["b"], "c": resources()["a"]},
    ],
)
def test_requires_exactly_the_a_and_b_resource_sets_before_execution(
    invalid_resources,
):
    calls = []

    with pytest.raises(ValueError):
        execute(
            resources_by_strategy=invalid_resources,
            retrieve=lambda *args, **kwargs: calls.append((args, kwargs)),
        )

    assert calls == []


@pytest.mark.parametrize(
    ("rerank", "reranker_config"),
    [(None, {"model": "x"}), (object(), {"model": "x"}), (list, None)],
)
def test_requires_the_reranker_and_its_config_before_any_experiment(
    rerank, reranker_config
):
    calls = []

    with pytest.raises(ValueError):
        execute(
            rerank=rerank,
            reranker_config=reranker_config,
            retrieve=lambda *args, **kwargs: calls.append((args, kwargs)),
        )

    assert calls == []


@pytest.mark.parametrize("dependency", ["retrieve", "clock"])
def test_requires_callable_optional_dependencies_before_execution(dependency):
    with pytest.raises(ValueError, match=dependency):
        execute(**{dependency: object()})


@pytest.mark.parametrize(
    "field", ["rows", "keyword_index", "vector_index", "input_manifest"]
)
def test_requires_all_resource_fields_before_any_question(field):
    loaded_resources = resources()
    del loaded_resources["b"][field]
    calls = []

    with pytest.raises(ValueError, match="strategy 'b'"):
        execute(
            resources_by_strategy=loaded_resources,
            retrieve=lambda *args, **kwargs: calls.append((args, kwargs)),
        )

    assert calls == []


def test_retrieval_failure_stops_the_matrix_without_returning_partial_results():
    error = RuntimeError("synthetic retrieval failure")
    calls = []

    def failing_retrieve(*args, **kwargs):
        calls.append((args, kwargs))
        raise error

    with pytest.raises(RuntimeError) as caught:
        execute(retrieve=failing_retrieve)

    assert caught.value is error
    assert len(calls) == 1


def test_inputs_resources_and_reranker_config_are_not_modified():
    matrix = build_development_experiment_matrix()
    inputs = prepared_inputs()
    loaded_resources = resources()
    config = {
        "schema_version": "reranker.v1",
        "model_id": "synthetic-reranker",
        "revision": "a" * 40,
    }
    # Loaded indexes are opaque shared handles, not copyable value records.
    index_handles = {
        id(resource[field]): resource[field]
        for resource in loaded_resources.values()
        for field in ("keyword_index", "vector_index")
    }
    before = deepcopy((matrix, inputs, loaded_resources, config), memo=index_handles)

    execute(
        matrix=matrix,
        prepared_inputs=inputs,
        resources_by_strategy=loaded_resources,
        reranker_config=config,
    )

    assert (matrix, inputs, loaded_resources, config) == before
