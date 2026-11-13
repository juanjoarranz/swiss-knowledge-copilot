"""Build the immutable work list for the fifty-answer evaluation."""

from copy import deepcopy

import pytest
from knowledge_copilot.evaluation.answer_tasks import build_answer_tasks

from knowledge_copilot.evaluation.answer_plan import build_answer_evaluation_plan


def selection() -> dict:
    return {
        "schema_version": "development-retrieval-selection.v1",
        "selection_scope": "development-only",
        "reserved_status": "locked-unseen",
        "selection_fingerprint": "approved-selection-fingerprint",
        "selected_experiment_id": "development.a.reranked",
        "selected_configuration": {
            "strategy": "a",
            "retrieval_path": "reranked",
            "metric_top_k": 5,
            "branch_k": 20,
            "rrf_rank_constant": 60,
        },
    }


def golden_set() -> dict:
    def question(question_id: str, language: str) -> dict:
        return {
            "id": question_id,
            "question": f"Exact frozen wording for {question_id}?",
            "language": language,
            "category": "answerable",
            "expected_behavior": "answer_with_citations",
            "required_facts": [{"id": "f1", "evidence": [{"quote": "Frozen span"}]}],
            "needs_legal_disclaimer": False,
        }

    return {
        "version": 1,
        "development": [
            question(f"seed-{index:03d}", "fr" if index == 2 else "en")
            for index in range(1, 21)
        ]
        + [question(f"dev-{index:03d}", "en") for index in range(1, 11)],
        "reserved": [
            question(f"reserved-{index:03d}", "fr" if index == 1 else "en")
            for index in range(1, 21)
        ],
    }


def freeze_manifest() -> dict:
    return {
        "schema_version": "golden-set-freeze.v1",
        "audit": {"dataset_version": 1, "fingerprint": "frozen-golden-fingerprint"},
    }


def inputs() -> tuple[dict, dict, dict, dict]:
    approved = selection()
    dataset = golden_set()
    frozen = freeze_manifest()
    plan = build_answer_evaluation_plan(approved, dataset, frozen)
    return plan, approved, dataset, frozen


def test_returns_exactly_fifty_ordered_tasks_with_original_annotations():
    plan, approved, dataset, frozen = inputs()

    tasks = build_answer_tasks(plan, approved, dataset, frozen)

    assert len(tasks) == 50
    assert [task["split"] for task in tasks] == ["development"] * 30 + [
        "reserved"
    ] * 20
    assert [task["question"]["id"] for task in tasks] == plan["question_ids"]
    assert tasks[1]["question"]["language"] == "fr"
    assert tasks[30]["question"]["language"] == "fr"
    assert tasks[0]["question"] == dataset["development"][0]
    assert tasks[-1]["question"] == dataset["reserved"][-1]
    assert all(set(task) == {"split", "question"} for task in tasks)


def test_rejects_a_tampered_or_changed_plan_before_creating_tasks():
    plan, approved, dataset, frozen = inputs()
    plan["retrieval"]["path"] = "bm25"

    with pytest.raises(ValueError, match="plan"):
        build_answer_tasks(plan, approved, dataset, frozen)


def test_rejects_a_different_selection_or_question_order():
    plan, approved, dataset, frozen = inputs()
    changed_selection = deepcopy(approved)
    changed_selection["selection_fingerprint"] = "another-selection"

    with pytest.raises(ValueError, match="plan"):
        build_answer_tasks(plan, changed_selection, dataset, frozen)

    dataset["reserved"].reverse()
    with pytest.raises(ValueError):
        build_answer_tasks(plan, approved, dataset, frozen)


def test_returns_independent_copies_without_mutating_frozen_inputs():
    plan, approved, dataset, frozen = inputs()
    before = deepcopy((plan, approved, dataset, frozen))

    tasks = build_answer_tasks(plan, approved, dataset, frozen)
    tasks[0]["question"]["required_facts"][0]["evidence"][0]["quote"] = "changed"
    tasks[30]["question"]["question"] = "changed"

    assert (plan, approved, dataset, frozen) == before
    assert tasks[0]["question"] is not dataset["development"][0]
    assert tasks[30]["question"] is not dataset["reserved"][0]
