"""Check the operational adapter without opening real reserved retrieval."""

import importlib
import json
from pathlib import Path

import pytest

from knowledge_copilot.evaluation.reserved_comparison import compare_reserved_run_set
from knowledge_copilot.evaluation.reserved_plan import build_reserved_evaluation_plan
from knowledge_copilot.evaluation.reserved_run_set import build_reserved_run_set


@pytest.fixture
def runner(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    return importlib.import_module("run_reserved_evaluation")


def test_real_adapter_routes_two_runs_and_builds_comparison(runner, monkeypatch):
    plan = build_reserved_evaluation_plan(
        {
            "schema_version": "development-retrieval-selection.v1",
            "selection_scope": "development-only",
            "reserved_status": "locked-unseen",
            "selection_fingerprint": "selection",
            "selected_experiment_id": "development.a.reranked",
            "selected_configuration": {
                "strategy": "a",
                "retrieval_path": "reranked",
                "metric_top_k": 5,
                "branch_k": 20,
                "rrf_rank_constant": 60,
            },
        }
    )
    questions = [
        {
            "id": f"reserved-{index:03d}",
            "question": f"Synthetic question {index}",
            "language": "en" if index <= 13 else "fr",
            "category": "answerable",
            "required_facts": [
                {
                    "id": "fact",
                    "text": "evidence",
                    "evidence": [
                        {
                            "source_unit_id": "source",
                            "locator": "demo#one",
                            "char_start": 0,
                            "char_end": 8,
                            "quote": "evidence",
                        }
                    ],
                }
            ],
        }
        for index in range(1, 21)
    ]
    candidate = {
        "retrieval_id": "a-one",
        "source_unit_id": "source",
        "locator": "demo#one",
        "doc_id": "demo",
        "language": "en",
        "text": "evidence",
        "char_start": 0,
        "char_end": 8,
        "score": 1.0,
    }
    inputs = {
        "split": "reserved",
        "plan_fingerprint": plan["plan_fingerprint"],
        "golden_set_fingerprint": "golden",
        "question_count": 20,
        "questions": questions,
        "missing_question_ids": [],
        "query_vectors": {question["id"]: [1.0, 0.0] for question in questions},
        "query_embedding_cache_keys": {
            question["id"]: question["id"] for question in questions
        },
    }
    resources = {
        "rows": [candidate],
        "keyword_index": object(),
        "vector_index": object(),
        "input_manifest": {"strategy": "a"},
    }
    rerank = object()
    calls = []

    def retrieve(question, rows, **options):
        calls.append(options)
        assert rows == [candidate]
        assert options["branch_k"] == 20
        assert options["rrf_rank_constant"] == 60
        assert all(
            options[field] is None
            for field in ("doc_id", "source_language", "publisher")
        )
        return {"eligible_count": 1, "candidates": [candidate]}

    monkeypatch.setattr(runner, "retrieve_answer_candidates", retrieve)
    ticks = iter([1.0, 1.01, 2.0, 2.02])
    monkeypatch.setattr(runner, "perf_counter", lambda: next(ticks))
    execution = runner.run_retrieval(plan, inputs, resources, rerank, {"model": "test"})
    assert len(calls) == 40
    assert all(
        call["rerank"] is rerank and call["query_embedding"] == [1.0, 0.0]
        for call in calls[:20]
    )
    assert all(
        call["rerank"] is None and call["query_embedding"] is None
        for call in calls[20:]
    )
    run_set = build_reserved_run_set(
        execution["execution_result"],
        execution["run_contexts"],
        created_at_utc="2026-11-08T12:00:00+00:00",
    )
    comparison = compare_reserved_run_set(run_set)
    assert comparison["row_count"] == 2
    assert [row["metrics"]["fact_recall"] for row in comparison["rows"]] == [1.0, 1.0]
    assert [row["timings_ms"]["total"] for row in comparison["rows"]] == pytest.approx(
        [10.0, 20.0]
    )
    assert all(
        len(item["record"]["run"]["results"]) == 20 for item in run_set["records"]
    )
    json.dumps({"run_set": run_set, "comparison": comparison}, allow_nan=False)


@pytest.mark.parametrize(
    "existing",
    [
        "reserved-retrieval-evaluation.v1.lock",
        "reserved-retrieval-evaluation.v1.previous.json",
    ],
)
def test_existing_claim_or_results_block_before_input_access(
    runner, monkeypatch, tmp_path, existing
):
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    results = tmp_path / runner.RESULTS_DIR
    results.mkdir(parents=True)
    (results / existing).touch()
    with pytest.raises(FileExistsError, match="refusing a rerun"):
        runner.main()
