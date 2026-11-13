"""Check one-shot execution of the declared reserved retrieval plan."""

import pytest

from knowledge_copilot.evaluation.reserved_execution import (
    run_reserved_evaluation_plan,
)
from knowledge_copilot.utils.fingerprint import canonical_sha256


def reserved_plan() -> dict:
    payload = {
        "schema_version": "reserved-retrieval-plan.v1",
        "source_selection_fingerprint": "selection-fingerprint",
        "split": "reserved",
        "question_count": 20,
        "plan_status": "declared-before-reserved",
        "role_bindings": {
            "selected": "reserved.a.reranked",
            "matched_keyword_comparator": "reserved.a.bm25",
        },
        "unique_runs": [
            {
                "run_id": "reserved.a.reranked",
                "strategy": "a",
                "retrieval_path": "reranked",
                "settings": {
                    "metric_top_k": 5,
                    "branch_k": 20,
                    "rrf_rank_constant": 60,
                },
                "roles": ["selected"],
            },
            {
                "run_id": "reserved.a.bm25",
                "strategy": "a",
                "retrieval_path": "bm25",
                "settings": {
                    "metric_top_k": 5,
                    "branch_k": 20,
                    "rrf_rank_constant": 60,
                },
                "roles": ["matched_keyword_comparator"],
            },
        ],
        "unique_run_count": 2,
        "planned_question_result_count": 40,
        "guardrails": {
            "reserved_opened": False,
            "run_limit_per_unique_configuration": 1,
            "selection_must_remain_unchanged": True,
            "post_result_changes_are_exploratory": True,
        },
    }
    return {**payload, "plan_fingerprint": canonical_sha256(payload)}


def prepared_inputs() -> dict:
    questions = [
        {"id": f"reserved-{index:03d}", "question": f"Question {index}"}
        for index in range(1, 21)
    ]
    return {
        "split": "reserved",
        "reserved_status": "opened-for-declared-plan",
        "plan_fingerprint": reserved_plan()["plan_fingerprint"],
        "golden_set_fingerprint": "frozen-golden-fingerprint",
        "question_count": 20,
        "questions": questions,
        "query_vectors": {question["id"]: [0.1, 0.2, 0.3] for question in questions},
        "missing_question_ids": [],
    }


def test_executes_each_unique_run_once_over_the_same_reserved_questions():
    plan = reserved_plan()
    inputs = prepared_inputs()
    calls = []

    def execute_run(*, run, questions, query_vectors):
        calls.append((run, questions, query_vectors))
        return {"question_ids": [question["id"] for question in questions]}

    result = run_reserved_evaluation_plan(plan, inputs, execute_run)

    assert [call[0]["run_id"] for call in calls] == [
        "reserved.a.reranked",
        "reserved.a.bm25",
    ]
    assert len(calls) == plan["unique_run_count"]
    assert all(
        [question["id"] for question in questions]
        == [question["id"] for question in inputs["questions"]]
        for _, questions, _ in calls
    )
    assert all(set(vectors) == set(inputs["query_vectors"]) for _, _, vectors in calls)
    assert result["split"] == "reserved"
    assert result["plan_fingerprint"] == plan["plan_fingerprint"]
    assert result["golden_set_fingerprint"] == inputs["golden_set_fingerprint"]
    assert result["run_count"] == 2
    assert [run["run_id"] for run in result["run_results"]] == [
        "reserved.a.reranked",
        "reserved.a.bm25",
    ]
    assert all(
        len(run["batch_result"]["question_ids"]) == 20 for run in result["run_results"]
    )


def test_callback_mutations_do_not_affect_later_runs_or_caller_inputs():
    plan = reserved_plan()
    inputs = prepared_inputs()
    inputs["questions"][0]["annotations"] = {"facts": ["original fact"]}
    calls = []

    def execute_run(*, run, questions, query_vectors):
        assert run["settings"]["metric_top_k"] == 5
        assert questions[0]["annotations"]["facts"] == ["original fact"]
        assert query_vectors["reserved-001"] == [0.1, 0.2, 0.3]
        calls.append(run["run_id"])
        run["run_id"] = "changed"
        run["settings"]["metric_top_k"] = 1
        questions[0]["annotations"]["facts"].append("changed")
        query_vectors["reserved-001"][0] = 99
        return {"status": "completed"}

    result = run_reserved_evaluation_plan(plan, inputs, execute_run)

    assert calls == ["reserved.a.reranked", "reserved.a.bm25"]
    assert [run["run_id"] for run in result["run_results"]] == calls
    assert all(run["settings"]["metric_top_k"] == 5 for run in plan["unique_runs"])
    assert [run["run_id"] for run in plan["unique_runs"]] == calls
    assert inputs["questions"][0]["annotations"]["facts"] == ["original fact"]
    assert inputs["query_vectors"]["reserved-001"] == [0.1, 0.2, 0.3]


@pytest.mark.parametrize(
    ("target", "field", "value"),
    [
        ("plan", "split", "development"),
        ("inputs", "split", "development"),
        ("inputs", "plan_fingerprint", "another-plan"),
        ("plan", "plan_fingerprint", None),
        ("inputs", "questions", []),
        ("inputs", "question_count", 19),
        ("plan", "question_count", 19),
        ("inputs", "missing_question_ids", ["reserved-001"]),
        ("inputs", "query_vectors", {}),
        ("inputs", "query_vectors", {"reserved-001": [0.1]}),
    ],
)
def test_invalid_inputs_are_rejected_before_any_run(target, field, value):
    plan = reserved_plan()
    inputs = prepared_inputs()
    payload = plan if target == "plan" else inputs
    payload[field] = value
    calls = []

    def execute_run(**kwargs):
        calls.append(kwargs)
        return {}

    with pytest.raises(ValueError):
        run_reserved_evaluation_plan(plan, inputs, execute_run)

    assert calls == []


def test_rejects_plan_content_changed_after_its_fingerprint_was_declared():
    plan = reserved_plan()
    plan["unique_runs"][0]["retrieval_path"] = "bm25"
    calls = []

    with pytest.raises(ValueError, match="fingerprint"):
        run_reserved_evaluation_plan(
            plan,
            prepared_inputs(),
            lambda **kwargs: calls.append(kwargs),
        )

    assert calls == []


@pytest.mark.parametrize(
    "mutation",
    [
        lambda plan: plan.__setitem__("schema_version", "wrong"),
        lambda plan: plan.__setitem__("plan_status", "reserved-already-opened"),
        lambda plan: plan["guardrails"].__setitem__("reserved_opened", True),
        lambda plan: plan.__setitem__("planned_question_result_count", 39),
        lambda plan: plan["unique_runs"].append(plan["unique_runs"][0]),
    ],
)
def test_rejects_a_fingerprinted_plan_that_violates_its_execution_contract(mutation):
    plan = reserved_plan()
    mutation(plan)
    payload = {key: value for key, value in plan.items() if key != "plan_fingerprint"}
    plan["plan_fingerprint"] = canonical_sha256(payload)
    calls = []

    with pytest.raises(ValueError):
        run_reserved_evaluation_plan(
            plan,
            prepared_inputs(),
            lambda **kwargs: calls.append(kwargs),
        )

    assert calls == []


def test_executes_one_run_when_selected_path_is_the_bm25_comparator():
    plan = reserved_plan()
    plan["role_bindings"] = {
        "selected": "reserved.a.bm25",
        "matched_keyword_comparator": "reserved.a.bm25",
    }
    plan["unique_runs"] = [
        {
            "run_id": "reserved.a.bm25",
            "strategy": "a",
            "retrieval_path": "bm25",
            "settings": {
                "metric_top_k": 5,
                "branch_k": 20,
                "rrf_rank_constant": 60,
            },
            "roles": ["selected", "matched_keyword_comparator"],
        }
    ]
    plan["unique_run_count"] = 1
    plan["planned_question_result_count"] = 20
    payload = {key: value for key, value in plan.items() if key != "plan_fingerprint"}
    plan["plan_fingerprint"] = canonical_sha256(payload)
    inputs = prepared_inputs()
    inputs["plan_fingerprint"] = plan["plan_fingerprint"]
    calls = []

    def execute_run(**kwargs):
        calls.append(kwargs)
        return {"question_count": len(kwargs["questions"])}

    result = run_reserved_evaluation_plan(plan, inputs, execute_run)

    assert len(calls) == 1
    assert result["run_count"] == 1
    assert result["run_results"][0]["roles"] == [
        "selected",
        "matched_keyword_comparator",
    ]
    assert result["run_results"][0]["batch_result"] == {"question_count": 20}


def test_run_failure_propagates_without_retrying_the_configuration():
    calls = []

    def fail_once(**kwargs):
        calls.append(kwargs["run"]["run_id"])
        raise RuntimeError("retrieval failed")

    with pytest.raises(RuntimeError, match="retrieval failed"):
        run_reserved_evaluation_plan(reserved_plan(), prepared_inputs(), fail_once)

    assert calls == ["reserved.a.reranked"]
