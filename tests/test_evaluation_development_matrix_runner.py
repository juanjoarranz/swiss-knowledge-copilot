"""Check orchestration of the matched development retrieval experiments."""

from copy import deepcopy

import pytest

from knowledge_copilot.evaluation.development_matrix_runner import (
    run_development_experiment_matrix,
)
from knowledge_copilot.evaluation.experiment_matrix import (
    build_development_experiment_matrix,
)


def prepared_inputs() -> dict:
    questions = [
        {
            "id": (
                f"seed-{index:03d}" if index <= 20 else f"dev-{index - 20:03d}"
            ),
            "question": f"Question {index}",
        }
        for index in range(1, 31)
    ]
    query_vectors = {
        question["id"]: [float(index), 0.0]
        for index, question in enumerate(questions, start=1)
    }
    return {
        "split": "development",
        "golden_set_fingerprint": "frozen-golden-fingerprint",
        "question_count": 30,
        "questions": questions,
        "embedding": {"model": "text-embedding-3-small", "dimensions": 2},
        "query_vectors": query_vectors,
        "missing_question_ids": [],
    }


def test_executes_all_eight_experiments_once_in_matrix_order():
    matrix = build_development_experiment_matrix()
    inputs = prepared_inputs()
    calls = []

    def execute_experiment(*, experiment, settings, questions, query_vectors):
        calls.append(
            {
                "experiment": experiment,
                "settings": settings,
                "question_ids": [question["id"] for question in questions],
                "query_vector_ids": list(query_vectors),
            }
        )
        return {
            "results": [{"id": question["id"]} for question in questions],
            "summary": {"marker": experiment["experiment_id"]},
            "slices": {},
        }

    result = run_development_experiment_matrix(matrix, inputs, execute_experiment)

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
    expected_question_ids = [question["id"] for question in inputs["questions"]]

    assert [call["experiment"]["experiment_id"] for call in calls] == (
        expected_experiment_ids
    )
    assert all(call["settings"] == matrix["settings"] for call in calls)
    assert all(call["question_ids"] == expected_question_ids for call in calls)
    assert all(call["query_vector_ids"] == expected_question_ids for call in calls)
    assert result["split"] == "development"
    assert result["golden_set_fingerprint"] == "frozen-golden-fingerprint"
    assert result["settings"] == {
        "metric_top_k": 5,
        "branch_k": 20,
        "rrf_rank_constant": 60,
    }
    assert result["experiment_count"] == 8
    assert [
        report["experiment_id"] for report in result["experiment_reports"]
    ] == expected_experiment_ids


def test_preserves_each_complete_batch_report_under_its_experiment():
    matrix = build_development_experiment_matrix()
    inputs = prepared_inputs()

    def execute_experiment(*, experiment, settings, questions, query_vectors):
        return {
            "results": [{"id": questions[0]["id"]}],
            "summary": {
                "experiment_id": experiment["experiment_id"],
                "metric_top_k": settings["metric_top_k"],
                "vector_count": len(query_vectors),
            },
            "slices": {"language": {}},
        }

    result = run_development_experiment_matrix(matrix, inputs, execute_experiment)
    first = result["experiment_reports"][0]

    assert first == {
        "experiment_id": "development.a.bm25",
        "strategy": "a",
        "retrieval_path": "bm25",
        "batch_report": {
            "results": [{"id": "seed-001"}],
            "summary": {
                "experiment_id": "development.a.bm25",
                "metric_top_k": 5,
                "vector_count": 30,
            },
            "slices": {"language": {}},
        },
    }


def test_each_execution_receives_isolated_copies_and_inputs_remain_unchanged():
    matrix = build_development_experiment_matrix()
    inputs = prepared_inputs()
    matrix_before = deepcopy(matrix)
    inputs_before = deepcopy(inputs)
    observed_question_counts = []
    observed_first_vectors = []

    def execute_experiment(*, experiment, settings, questions, query_vectors):
        observed_question_counts.append(len(questions))
        observed_first_vectors.append(query_vectors["seed-001"][:])
        questions.pop()
        query_vectors["seed-001"][0] = -1.0
        settings["metric_top_k"] = 999
        experiment["strategy"] = "changed"
        return {"results": [], "summary": {}, "slices": {}}

    result = run_development_experiment_matrix(matrix, inputs, execute_experiment)
    result["experiment_reports"][0]["batch_report"]["summary"]["changed"] = True
    result["settings"]["metric_top_k"] = 999

    assert observed_question_counts == [30] * 8
    assert observed_first_vectors == [[1.0, 0.0]] * 8
    assert matrix == matrix_before
    assert inputs == inputs_before


@pytest.mark.parametrize(
    ("matrix_split", "input_split"),
    [("reserved", "development"), ("development", "reserved")],
)
def test_rejects_non_development_splits_before_execution(
    matrix_split, input_split
):
    matrix = build_development_experiment_matrix()
    inputs = prepared_inputs()
    matrix["split"] = matrix_split
    inputs["split"] = input_split
    calls = []

    with pytest.raises(ValueError):
        run_development_experiment_matrix(
            matrix, inputs, lambda **kwargs: calls.append(kwargs)
        )

    assert calls == []


@pytest.mark.parametrize(
    "break_inputs",
    [
        lambda inputs: inputs["missing_question_ids"].append("dev-010"),
        lambda inputs: inputs["query_vectors"].pop("dev-010"),
        lambda inputs: inputs["query_vectors"].__setitem__("reserved-001", [1.0, 0.0]),
    ],
)
def test_requires_complete_query_vector_coverage_before_execution(break_inputs):
    matrix = build_development_experiment_matrix()
    inputs = prepared_inputs()
    break_inputs(inputs)
    calls = []

    with pytest.raises(ValueError):
        run_development_experiment_matrix(
            matrix, inputs, lambda **kwargs: calls.append(kwargs)
        )

    assert calls == []


def test_stops_immediately_when_an_experiment_fails():
    matrix = build_development_experiment_matrix()
    inputs = prepared_inputs()
    attempted = []

    def execute_experiment(*, experiment, **kwargs):
        attempted.append(experiment["experiment_id"])
        if experiment["experiment_id"] == "development.a.vector":
            raise RuntimeError("vector index unavailable")
        return {"results": [], "summary": {}, "slices": {}}

    with pytest.raises(RuntimeError, match="vector index unavailable"):
        run_development_experiment_matrix(matrix, inputs, execute_experiment)

    assert attempted == ["development.a.bm25", "development.a.vector"]
