"""Check preparation of inputs for the declared reserved evaluation plan."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from knowledge_copilot.evaluation.reserved_inputs import prepare_reserved_inputs
from knowledge_copilot.retrieval.embeddings import (
    embedding_cache_key,
    save_cached_embedding,
)
from knowledge_copilot.utils.fingerprint import canonical_sha256

MODEL = "text-embedding-3-small"
DIMENSIONS = 3


def question(question_id: str, language: str = "en") -> dict:
    return {
        "id": question_id,
        "question": f"Question text for {question_id}",
        "language": language,
        "category": "answerable",
        "required_facts": [],
    }


def golden_set() -> dict:
    development = [question(f"seed-{index:03d}") for index in range(1, 21)]
    development += [question(f"dev-{index:03d}") for index in range(1, 11)]
    reserved = [
        question(
            f"reserved-{index:03d}",
            language="en" if index <= 13 else "fr",
        )
        for index in range(1, 21)
    ]
    return {"version": 1, "development": development, "reserved": reserved}


def freeze_manifest() -> dict:
    return {
        "schema_version": "golden-set-freeze.v1",
        "audit": {
            "dataset_version": 1,
            "fingerprint": "frozen-golden-fingerprint",
        },
    }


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


def cache_all_reserved_questions(cache_dir: Path, data: dict) -> dict[str, list]:
    expected_vectors = {}
    for index, row in enumerate(data["reserved"], start=1):
        key = embedding_cache_key(MODEL, row["question"], DIMENSIONS)
        vector = [float(index), 0.0, 0.0]
        save_cached_embedding(cache_dir, key, vector)
        expected_vectors[row["id"]] = vector
    return expected_vectors


def test_prepares_exactly_the_twenty_reserved_inputs_for_the_frozen_plan(
    tmp_path: Path,
):
    data = golden_set()
    expected_vectors = cache_all_reserved_questions(tmp_path, data)
    plan = reserved_plan()

    prepared = prepare_reserved_inputs(
        data,
        freeze_manifest(),
        plan,
        embedding_model=MODEL,
        dimensions=DIMENSIONS,
        cache_dir=tmp_path,
    )

    assert prepared["split"] == "reserved"
    assert prepared["reserved_status"] == "opened-for-declared-plan"
    assert prepared["plan_fingerprint"] == plan["plan_fingerprint"]
    assert prepared["golden_set_fingerprint"] == "frozen-golden-fingerprint"
    assert prepared["question_count"] == 20
    assert [row["id"] for row in prepared["questions"]] == [
        f"reserved-{index:03d}" for index in range(1, 21)
    ]
    assert [row["language"] for row in prepared["questions"]].count("en") == 13
    assert [row["language"] for row in prepared["questions"]].count("fr") == 7
    assert all(
        not row["id"].startswith(("seed-", "dev-")) for row in prepared["questions"]
    )
    assert prepared["embedding"] == {
        "model": MODEL,
        "dimensions": DIMENSIONS,
    }
    assert prepared["query_vectors"] == expected_vectors
    assert len(prepared["query_embedding_cache_keys"]) == 20
    assert prepared["cached_question_count"] == 20
    assert prepared["missing_question_ids"] == []


def test_rejects_a_plan_whose_content_no_longer_matches_its_fingerprint(
    tmp_path: Path,
):
    plan = reserved_plan()
    plan["unique_runs"][0]["settings"]["branch_k"] = 21

    with pytest.raises(ValueError, match="fingerprint"):
        prepare_reserved_inputs(
            golden_set(),
            freeze_manifest(),
            plan,
            embedding_model=MODEL,
            dimensions=DIMENSIONS,
            cache_dir=tmp_path,
        )


def test_rejects_a_validly_fingerprinted_plan_that_is_not_declared_before_reserved(
    tmp_path: Path,
):
    plan = reserved_plan()
    plan["plan_status"] = "reserved-already-opened"
    payload = {key: value for key, value in plan.items() if key != "plan_fingerprint"}
    plan["plan_fingerprint"] = canonical_sha256(payload)

    with pytest.raises(ValueError, match="declared-before-reserved"):
        prepare_reserved_inputs(
            golden_set(),
            freeze_manifest(),
            plan,
            embedding_model=MODEL,
            dimensions=DIMENSIONS,
            cache_dir=tmp_path,
        )


def test_rejects_a_plan_that_says_reserved_was_already_opened(
    tmp_path: Path,
):
    plan = reserved_plan()
    plan["guardrails"]["reserved_opened"] = True
    payload = {key: value for key, value in plan.items() if key != "plan_fingerprint"}
    plan["plan_fingerprint"] = canonical_sha256(payload)

    with pytest.raises(ValueError, match="reserved_opened"):
        prepare_reserved_inputs(
            golden_set(),
            freeze_manifest(),
            plan,
            embedding_model=MODEL,
            dimensions=DIMENSIONS,
            cache_dir=tmp_path,
        )


@pytest.mark.parametrize(
    "manifest",
    [
        {
            "schema_version": "wrong",
            "audit": {
                "dataset_version": 1,
                "fingerprint": "frozen-golden-fingerprint",
            },
        },
        {
            "schema_version": "golden-set-freeze.v1",
            "audit": {
                "dataset_version": 2,
                "fingerprint": "frozen-golden-fingerprint",
            },
        },
    ],
)
def test_rejects_wrong_freeze_schema_or_dataset_version(
    tmp_path: Path,
    manifest: dict,
):
    with pytest.raises(ValueError, match="freeze_manifest"):
        prepare_reserved_inputs(
            golden_set(),
            manifest,
            reserved_plan(),
            embedding_model=MODEL,
            dimensions=DIMENSIONS,
            cache_dir=tmp_path,
        )


@pytest.mark.parametrize(
    "alteration",
    ["incomplete", "duplicate", "reordered", "seed", "development"],
)
def test_rejects_a_reserved_split_that_does_not_match_the_frozen_roster(
    tmp_path: Path,
    alteration: str,
):
    data = golden_set()
    if alteration == "incomplete":
        data["reserved"].pop()
    elif alteration == "duplicate":
        data["reserved"][-1]["id"] = "reserved-001"
    elif alteration == "reordered":
        data["reserved"].reverse()
    elif alteration == "seed":
        data["reserved"][-1]["id"] = "seed-020"
    else:
        data["reserved"][-1]["id"] = "dev-010"

    with pytest.raises(ValueError, match="reserved"):
        prepare_reserved_inputs(
            data,
            freeze_manifest(),
            reserved_plan(),
            embedding_model=MODEL,
            dimensions=DIMENSIONS,
            cache_dir=tmp_path,
        )


@pytest.mark.parametrize(
    ("question_index", "language"),
    [(13, "en"), (0, "fr"), (0, "de")],
)
def test_rejects_an_invalid_reserved_language_composition(
    tmp_path: Path,
    question_index: int,
    language: str,
):
    data = golden_set()
    data["reserved"][question_index]["language"] = language

    with pytest.raises(ValueError, match="language"):
        prepare_reserved_inputs(
            data,
            freeze_manifest(),
            reserved_plan(),
            embedding_model=MODEL,
            dimensions=DIMENSIONS,
            cache_dir=tmp_path,
        )


def test_loads_exact_question_text_and_continues_after_a_cache_miss(tmp_path: Path):
    data = golden_set()
    data["reserved"][0]["question"] = "  Exact question text\n"
    expected_vectors = cache_all_reserved_questions(tmp_path, data)
    missing_key = embedding_cache_key(
        MODEL, data["reserved"][0]["question"], DIMENSIONS
    )
    (tmp_path / f"{missing_key}.json").unlink()
    expected_vectors.pop("reserved-001")
    exact_text = "  Another exact question text\n"
    data["reserved"][1]["question"] = exact_text
    exact_key = embedding_cache_key(MODEL, exact_text, DIMENSIONS)
    save_cached_embedding(tmp_path, exact_key, [42.0, 0.0, 0.0])
    expected_vectors["reserved-002"] = [42.0, 0.0, 0.0]

    prepared = prepare_reserved_inputs(
        data,
        freeze_manifest(),
        reserved_plan(),
        embedding_model=MODEL,
        dimensions=DIMENSIONS,
        cache_dir=tmp_path,
    )

    assert prepared["query_vectors"] == expected_vectors
    assert prepared["cached_question_count"] == 19
    assert prepared["missing_question_ids"] == ["reserved-001"]
    assert len(prepared["query_embedding_cache_keys"]) == 20
    assert prepared["query_embedding_cache_keys"]["reserved-002"] == exact_key
    assert prepared["questions"][1]["question"] == exact_text


@pytest.mark.parametrize("corruption", ["json", "dimensions", "values", "key"])
def test_propagates_invalid_cache_errors(tmp_path: Path, corruption: str):
    data = golden_set()
    key = embedding_cache_key(MODEL, data["reserved"][0]["question"], DIMENSIONS)
    payload = {"key": key, "embedding": [1.0, 0.0, 0.0]}
    if corruption == "dimensions":
        payload["embedding"] = [1.0, 0.0]
    elif corruption == "values":
        payload["embedding"] = [True, 0.0, 0.0]
    elif corruption == "key":
        payload["key"] = "wrong-cache-key"
    serialized = "{" if corruption == "json" else json.dumps(payload)
    (tmp_path / f"{key}.json").write_text(serialized, encoding="utf-8")

    with pytest.raises(ValueError):
        prepare_reserved_inputs(
            data,
            freeze_manifest(),
            reserved_plan(),
            embedding_model=MODEL,
            dimensions=DIMENSIONS,
            cache_dir=tmp_path,
        )


def test_prepared_questions_do_not_share_nested_state_with_inputs(tmp_path: Path):
    data = golden_set()
    data["reserved"][0]["required_facts"] = [
        {"accepted_spans": [{"text": "Original evidence"}]}
    ]
    manifest = freeze_manifest()
    plan = reserved_plan()
    originals = deepcopy((data, manifest, plan))
    cache_all_reserved_questions(tmp_path, data)

    prepared = prepare_reserved_inputs(
        data,
        manifest,
        plan,
        embedding_model=MODEL,
        dimensions=DIMENSIONS,
        cache_dir=tmp_path,
    )

    assert (data, manifest, plan) == originals
    prepared["questions"][0]["required_facts"][0]["accepted_spans"][0][
        "text"
    ] = "Changed evidence"
    prepared["questions"][0]["id"] = "changed-id"
    prepared["questions"].pop()
    prepared["query_vectors"]["reserved-001"][0] = -1.0
    assert (data, manifest, plan) == originals

    reloaded = prepare_reserved_inputs(
        data,
        manifest,
        plan,
        embedding_model=MODEL,
        dimensions=DIMENSIONS,
        cache_dir=tmp_path,
    )
    assert reloaded["questions"] == originals[0]["reserved"]
    assert reloaded["query_vectors"]["reserved-001"] == [1.0, 0.0, 0.0]
