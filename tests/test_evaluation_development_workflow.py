"""Check orchestration of the complete development retrieval evaluation."""

from pathlib import Path

import pytest

from knowledge_copilot.evaluation.development_workflow import (
    run_development_retrieval_evaluation,
)


def questions() -> list[dict]:
    ids = [
        *(f"seed-{index:03d}" for index in range(1, 21)),
        *(f"dev-{index:03d}" for index in range(1, 11)),
    ]
    return [
        {
            "id": question_id,
            "question": f"Find evidence for {question_id}",
            "language": "en" if index % 3 else "fr",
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
        for index, question_id in enumerate(ids, start=1)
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
            row["id"]: [float(index), 0.0]
            for index, row in enumerate(rows, start=1)
        },
        "cached_question_count": 30,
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


class StepClock:
    def __init__(self):
        self.value = 0.0

    def __call__(self):
        current = self.value
        self.value += 0.01
        return current


def test_produces_the_reproducible_run_set_and_controlled_comparison(tmp_path: Path):
    load_calls = []

    def load_resources(root, strategy):
        assert root == tmp_path
        load_calls.append(("resources", strategy))
        return {
            "rows": [candidate(strategy)],
            "keyword_index": object(),
            "vector_index": object(),
            "input_manifest": {
                "schema_version": "vector-inputs.v1",
                "strategy": strategy,
            },
        }

    def rerank(*args, **kwargs):
        return []

    def load_reranker(config):
        assert config["model_id"] == "synthetic-reranker"
        load_calls.append(("reranker", config["model_id"]))
        return rerank

    def retrieve(question, rows, **options):
        strategy = rows[0]["retrieval_id"].split("-", 1)[0]
        return {
            "candidates": [candidate(strategy)],
            "eligible_count": len(rows),
        }

    result = run_development_retrieval_evaluation(
        tmp_path,
        prepared_inputs(),
        reranker_config={
            "schema_version": "reranker.v1",
            "model_id": "synthetic-reranker",
            "revision": "a" * 40,
        },
        created_at_utc="2026-11-06T12:00:00+00:00",
        load_resources=load_resources,
        load_reranker=load_reranker,
        retrieve=retrieve,
        clock=StepClock(),
    )

    assert result["schema_version"] == "development-retrieval-evaluation.v1"
    assert result["run_set"]["record_count"] == 8
    assert result["run_set"]["split"] == "development"
    assert result["comparison"]["row_count"] == 8
    assert result["comparison"]["split"] == "development"
    assert result["comparison"]["source_run_set_fingerprint"] == (
        result["run_set"]["run_set_fingerprint"]
    )
    assert "selection" not in result
    assert load_calls == [
        ("resources", "a"),
        ("resources", "b"),
        ("reranker", "synthetic-reranker"),
    ]


def test_missing_query_vectors_fail_before_loading_dependencies(tmp_path: Path):
    inputs = prepared_inputs()
    del inputs["query_vectors"]["dev-010"]
    inputs["cached_question_count"] = 29
    inputs["missing_question_ids"] = ["dev-010"]
    calls = []

    def load_resources(*args):
        calls.append(("resources", args))

    def load_reranker(*args):
        calls.append(("reranker", args))

    with pytest.raises(ValueError, match="dev-010"):
        run_development_retrieval_evaluation(
            tmp_path,
            inputs,
            reranker_config={"model_id": "synthetic-reranker"},
            created_at_utc="2026-11-06T12:00:00+00:00",
            load_resources=load_resources,
            load_reranker=load_reranker,
        )

    assert calls == []


def test_actual_query_vectors_are_complete_even_when_missing_list_is_empty(
    tmp_path: Path,
):
    inputs = prepared_inputs()
    del inputs["query_vectors"]["seed-003"]
    calls = []

    def load_resources(*args):
        calls.append(("resources", args))

    def load_reranker(*args):
        calls.append(("reranker", args))

    with pytest.raises(ValueError, match="seed-003"):
        run_development_retrieval_evaluation(
            tmp_path,
            inputs,
            reranker_config={"model_id": "synthetic-reranker"},
            created_at_utc="2026-11-06T12:00:00+00:00",
            load_resources=load_resources,
            load_reranker=load_reranker,
        )

    assert calls == []


@pytest.mark.parametrize("field", ["query_vectors", "query_embedding_cache_keys"])
def test_rejects_unexpected_query_ids_before_loading_dependencies(
    tmp_path: Path,
    field: str,
):
    inputs = prepared_inputs()
    inputs[field]["reserved-001"] = [1.0, 0.0] if field == "query_vectors" else "key"
    calls = []

    def load_resources(*args):
        calls.append(("resources", args))

    def load_reranker(*args):
        calls.append(("reranker", args))

    with pytest.raises(ValueError, match="reserved-001"):
        run_development_retrieval_evaluation(
            tmp_path,
            inputs,
            reranker_config={"model_id": "synthetic-reranker"},
            created_at_utc="2026-11-06T12:00:00+00:00",
            load_resources=load_resources,
            load_reranker=load_reranker,
        )

    assert calls == []


def test_rejects_a_non_development_question_layout_before_loading(tmp_path: Path):
    inputs = prepared_inputs()
    inputs["questions"][-1]["id"] = "reserved-001"
    calls = []

    def load_resources(*args):
        calls.append(("resources", args))

    def load_reranker(*args):
        calls.append(("reranker", args))

    with pytest.raises(ValueError, match="reserved-001"):
        run_development_retrieval_evaluation(
            tmp_path,
            inputs,
            reranker_config={"model_id": "synthetic-reranker"},
            created_at_utc="2026-11-06T12:00:00+00:00",
            load_resources=load_resources,
            load_reranker=load_reranker,
        )

    assert calls == []
