"""Check declaration of the one-shot reserved retrieval evaluation plan."""

from copy import deepcopy

import pytest

from knowledge_copilot.evaluation.reserved_plan import (
    build_reserved_evaluation_plan,
)


def selection(*, strategy: str = "a", retrieval_path: str = "reranked") -> dict:
    return {
        "schema_version": "development-retrieval-selection.v1",
        "selection_fingerprint": "development-selection-fingerprint",
        "source_run_set_fingerprint": "development-run-set-fingerprint",
        "selection_scope": "development-only",
        "reserved_status": "locked-unseen",
        "selected_experiment_id": f"development.{strategy}.{retrieval_path}",
        "selected_configuration": {
            "strategy": strategy,
            "retrieval_path": retrieval_path,
            "metric_top_k": 5,
            "branch_k": 20,
            "rrf_rank_constant": 60,
        },
    }


def test_declares_selected_and_matched_bm25_roles_before_reserved_is_opened(
    capsys,
):
    plan = build_reserved_evaluation_plan(selection())

    assert plan["schema_version"] == "reserved-retrieval-plan.v1"
    assert plan["source_selection_fingerprint"] == (
        "development-selection-fingerprint"
    )
    assert plan["split"] == "reserved"
    assert plan["question_count"] == 20
    assert plan["plan_status"] == "declared-before-reserved"
    assert plan["role_bindings"] == {
        "selected": "reserved.a.reranked",
        "matched_keyword_comparator": "reserved.a.bm25",
    }
    assert plan["unique_runs"] == [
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
    ]
    assert plan["unique_run_count"] == 2
    assert plan["planned_question_result_count"] == 40
    assert plan["guardrails"] == {
        "reserved_opened": False,
        "run_limit_per_unique_configuration": 1,
        "selection_must_remain_unchanged": True,
        "post_result_changes_are_exploratory": True,
    }
    assert len(plan["plan_fingerprint"]) == 64
    assert capsys.readouterr().out == ""


def test_selected_bm25_uses_one_unique_run_for_both_roles():
    plan = build_reserved_evaluation_plan(
        selection(strategy="a", retrieval_path="bm25")
    )

    assert plan["role_bindings"] == {
        "selected": "reserved.a.bm25",
        "matched_keyword_comparator": "reserved.a.bm25",
    }
    assert plan["unique_runs"] == [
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
    assert plan["unique_run_count"] == 1
    assert plan["planned_question_result_count"] == 20


def test_same_selection_produces_the_same_plan_fingerprint():
    assert build_reserved_evaluation_plan(selection())["plan_fingerprint"] == (
        build_reserved_evaluation_plan(selection())["plan_fingerprint"]
    )


@pytest.mark.parametrize(
    "mutate",
    [
        lambda value: value["selected_configuration"].__setitem__(
            "retrieval_path", "vector"
        ),
        lambda value: value["selected_configuration"].__setitem__("branch_k", 30),
    ],
)
def test_configuration_change_changes_the_plan_fingerprint(mutate):
    original = selection()
    changed = selection()
    mutate(changed)
    changed["selected_experiment_id"] = (
        "development."
        f"{changed['selected_configuration']['strategy']}."
        f"{changed['selected_configuration']['retrieval_path']}"
    )

    assert build_reserved_evaluation_plan(changed)["plan_fingerprint"] != (
        build_reserved_evaluation_plan(original)["plan_fingerprint"]
    )


@pytest.mark.parametrize(
    "mutate",
    [
        lambda value: value.pop("selection_fingerprint"),
        lambda value: value.__setitem__("schema_version", "wrong"),
        lambda value: value.__setitem__("selection_scope", "reserved"),
        lambda value: value.__setitem__("reserved_status", "opened"),
    ],
)
def test_requires_a_development_only_selection_with_reserved_still_locked(mutate):
    value = selection()
    mutate(value)

    with pytest.raises(ValueError):
        build_reserved_evaluation_plan(value)


def test_rejects_a_selection_id_that_disagrees_with_its_configuration():
    value = selection()
    value["selected_experiment_id"] = "development.a.rrf"

    with pytest.raises(ValueError):
        build_reserved_evaluation_plan(value)


@pytest.mark.parametrize(
    ("field", "invalid"),
    [
        ("metric_top_k", 0),
        ("branch_k", True),
        ("rrf_rank_constant", 1.5),
    ],
)
def test_rejects_invalid_shared_settings(field, invalid):
    value = selection()
    value["selected_configuration"][field] = invalid

    with pytest.raises(ValueError):
        build_reserved_evaluation_plan(value)


def test_input_and_plan_do_not_share_mutable_state():
    value = selection()
    before = deepcopy(value)

    plan = build_reserved_evaluation_plan(value)
    plan["unique_runs"][0]["settings"]["branch_k"] = 999
    plan["unique_runs"][0]["roles"].append("changed")

    assert value == before
