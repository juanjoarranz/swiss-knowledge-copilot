"""Check the declared fifty-question answer evaluation plan."""

from copy import deepcopy

import pytest

from knowledge_copilot.evaluation.answer_plan import build_answer_evaluation_plan
from knowledge_copilot.evaluation.answer_tasks import build_answer_tasks
from knowledge_copilot.utils.fingerprint import canonical_sha256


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
    development_ids = [f"seed-{index:03d}" for index in range(1, 21)]
    development_ids += [f"dev-{index:03d}" for index in range(1, 11)]
    reserved_ids = [f"reserved-{index:03d}" for index in range(1, 21)]
    return {
        "version": 1,
        "development": [{"id": value} for value in development_ids],
        "reserved": [{"id": value} for value in reserved_ids],
    }


def freeze_manifest() -> dict:
    return {
        "schema_version": "golden-set-freeze.v1",
        "audit": {
            "dataset_version": 1,
            "fingerprint": "frozen-golden-fingerprint",
        },
    }


def test_declares_fifty_answers_with_approved_path_and_fixed_generation_settings():
    plan = build_answer_evaluation_plan(
        selection(),
        golden_set(),
        freeze_manifest(),
    )

    assert plan["schema_version"] == "answer-evaluation-plan.v1"
    assert plan["source_selection_fingerprint"] == "approved-selection-fingerprint"
    assert plan["golden_set_fingerprint"] == "frozen-golden-fingerprint"
    assert plan["question_count"] == 50
    assert plan["split_counts"] == {"development": 30, "reserved": 20}
    assert plan["question_ids"] == [
        row["id"]
        for split in ("development", "reserved")
        for row in golden_set()[split]
    ]
    assert plan["retrieval"] == {
        "strategy": "a",
        "path": "reranked",
        "doc_id": None,
        "source_language": None,
        "publisher": None,
    }
    assert plan["generation"] == {
        "model": "gpt-6-luna",
        "reasoning_effort": "none",
        "max_passages": 8,
        "max_source_tokens": 6000,
        "max_output_tokens": 2048,
    }
    assert plan["review_protocol"] == "answer-evaluation-protocol.v1"
    payload = {key: value for key, value in plan.items() if key != "plan_fingerprint"}
    assert plan["plan_fingerprint"] == canonical_sha256(payload)


def test_v2_plan_binds_a_separate_exploratory_corpus_and_same_frozen_questions():
    approved = selection()
    dataset = golden_set()
    freeze = freeze_manifest()
    original = build_answer_evaluation_plan(approved, dataset, freeze)
    v2 = build_answer_evaluation_plan(
        approved,
        dataset,
        freeze,
        corpus_version="v2",
        corpus_fingerprint="v2-corpus-fingerprint",
        vector_fingerprint="v2-vector-fingerprint",
    )

    assert v2["schema_version"] == "answer-evaluation-plan.v2"
    assert v2["evaluation_scope"] == "exploratory-after-corpus-repair"
    assert v2["corpus"]["version"] == "v2"
    assert v2["corpus"]["input_fingerprint"] == "v2-corpus-fingerprint"
    assert v2["corpus"]["vector_input_fingerprint"] == "v2-vector-fingerprint"
    assert v2["question_ids"] == original["question_ids"]
    assert v2["plan_fingerprint"] != original["plan_fingerprint"]
    assert len(build_answer_tasks(v2, approved, dataset, freeze)) == 50

    changed = deepcopy(v2)
    changed["corpus"]["input_fingerprint"] = "different"
    with pytest.raises(ValueError, match="does not match"):
        build_answer_tasks(changed, approved, dataset, freeze)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("schema_version", "unsupported"),
        ("selection_scope", "reserved-only"),
        ("reserved_status", "opened"),
        ("selection_fingerprint", ""),
        ("selected_experiment_id", "development.b.reranked"),
        ("selected_configuration", None),
    ],
)
def test_rejects_invalid_selection(field, value):
    approved = selection()
    approved[field] = value

    with pytest.raises(ValueError):
        build_answer_evaluation_plan(approved, golden_set(), freeze_manifest())


@pytest.mark.parametrize(("strategy", "path"), [("b", "reranked"), ("a", "bm25")])
def test_rejects_coherent_selection_outside_approved_path(strategy, path):
    approved = selection()
    approved["selected_experiment_id"] = f"development.{strategy}.{path}"
    approved["selected_configuration"].update(strategy=strategy, retrieval_path=path)

    with pytest.raises(ValueError, match="A/Reranked"):
        build_answer_evaluation_plan(approved, golden_set(), freeze_manifest())


@pytest.mark.parametrize("version", [None, True, "1", 2])
def test_rejects_unsupported_golden_set_version(version):
    dataset = golden_set()
    dataset["version"] = version

    with pytest.raises(ValueError):
        build_answer_evaluation_plan(selection(), dataset, freeze_manifest())


@pytest.mark.parametrize("split", ["development", "reserved"])
@pytest.mark.parametrize("defect", ["missing", "duplicate", "reordered", "invalid"])
def test_requires_exact_ordered_ids_in_each_split(split, defect):
    dataset = golden_set()
    questions = dataset[split]

    if defect == "missing":
        questions.pop()
    elif defect == "duplicate":
        questions[-1] = deepcopy(questions[0])
    elif defect == "reordered":
        questions.reverse()
    else:
        questions[0] = None

    with pytest.raises(ValueError):
        build_answer_evaluation_plan(selection(), dataset, freeze_manifest())


@pytest.mark.parametrize(
    "manifest",
    [
        {},
        {"schema_version": "unsupported", "audit": {}},
        {"schema_version": "golden-set-freeze.v1", "audit": None},
        {
            "schema_version": "golden-set-freeze.v1",
            "audit": {"dataset_version": 2, "fingerprint": "frozen"},
        },
        {
            "schema_version": "golden-set-freeze.v1",
            "audit": {"dataset_version": True, "fingerprint": "frozen"},
        },
        {
            "schema_version": "golden-set-freeze.v1",
            "audit": {"dataset_version": 1, "fingerprint": ""},
        },
    ],
)
def test_rejects_invalid_freeze_metadata(manifest):
    with pytest.raises(ValueError):
        build_answer_evaluation_plan(selection(), golden_set(), manifest)


@pytest.mark.parametrize("input_index", [0, 1, 2])
def test_rejects_non_dictionary_inputs(input_index):
    inputs = [selection(), golden_set(), freeze_manifest()]
    inputs[input_index] = None

    with pytest.raises(ValueError):
        build_answer_evaluation_plan(*inputs)


def test_plan_is_canonical_and_does_not_modify_or_alias_inputs():
    inputs = [selection(), golden_set(), freeze_manifest()]
    original = deepcopy(inputs)

    plan = build_answer_evaluation_plan(*inputs)
    reordered_inputs = [dict(reversed(list(value.items()))) for value in inputs]

    assert plan == build_answer_evaluation_plan(*reordered_inputs)
    assert inputs == original

    plan["question_ids"].clear()
    plan["split_counts"]["development"] = 0
    plan["retrieval"]["strategy"] = "b"

    assert inputs == original
