"""Check preparation of the frozen thirty-question development input set."""

from copy import deepcopy
from pathlib import Path

import pytest

from knowledge_copilot.evaluation.development_inputs import prepare_development_inputs
from knowledge_copilot.retrieval.embeddings import (
    embedding_cache_key,
    save_cached_embedding,
)

MODEL = "text-embedding-3-small"
DIMENSIONS = 3


def question(question_id: str) -> dict:
    return {
        "id": question_id,
        "question": f"Question text for {question_id}",
        "language": "fr" if question_id.endswith("002") else "en",
        "category": "answerable",
        "required_facts": [],
    }


def golden_set() -> dict:
    development = [question(f"seed-{index:03d}") for index in range(1, 21)]
    development += [question(f"dev-{index:03d}") for index in range(1, 11)]
    reserved = [question(f"reserved-{index:03d}") for index in range(1, 21)]
    return {"version": 1, "development": development, "reserved": reserved}


def freeze_manifest() -> dict:
    return {
        "schema_version": "golden-set-freeze.v1",
        "audit": {
            "dataset_version": 1,
            "fingerprint": "frozen-golden-fingerprint",
        },
    }


def prepare(tmp_path: Path, **overrides) -> dict:
    arguments = {
        "golden_set": golden_set(),
        "freeze_manifest": freeze_manifest(),
        "embedding_model": MODEL,
        "dimensions": DIMENSIONS,
        "cache_dir": tmp_path,
    }
    arguments.update(overrides)
    return prepare_development_inputs(**arguments)


def test_returns_only_the_thirty_development_questions_in_frozen_order(tmp_path: Path):
    prepared = prepare(tmp_path)

    assert prepared["split"] == "development"
    assert prepared["question_count"] == 30
    assert [row["id"] for row in prepared["questions"]] == [
        *(f"seed-{index:03d}" for index in range(1, 21)),
        *(f"dev-{index:03d}" for index in range(1, 11)),
    ]
    assert all(not row["id"].startswith("reserved-") for row in prepared["questions"])


def test_records_frozen_dataset_and_embedding_configuration(tmp_path: Path):
    prepared = prepare(tmp_path)

    assert prepared["golden_set_fingerprint"] == "frozen-golden-fingerprint"
    assert prepared["embedding"] == {"model": MODEL, "dimensions": DIMENSIONS}


def test_reports_cached_vectors_and_missing_ids_without_provider_calls(tmp_path: Path):
    data = golden_set()
    cached_ids = ("seed-001", "dev-010")
    expected_vectors = {}
    for question_id in cached_ids:
        row = next(item for item in data["development"] if item["id"] == question_id)
        key = embedding_cache_key(MODEL, row["question"], DIMENSIONS)
        vector = [float(len(expected_vectors) + 1), 0.0, 0.0]
        save_cached_embedding(tmp_path, key, vector)
        expected_vectors[question_id] = vector

    prepared = prepare(tmp_path, golden_set=data)

    assert prepared["cached_question_count"] == 2
    assert prepared["query_vectors"] == expected_vectors
    assert len(prepared["missing_question_ids"]) == 28
    assert set(cached_ids).isdisjoint(prepared["missing_question_ids"])
    assert len(prepared["query_embedding_cache_keys"]) == 30


def test_cache_keys_are_derived_from_exact_question_text(tmp_path: Path):
    prepared = prepare(tmp_path)
    first = prepared["questions"][0]

    assert prepared["query_embedding_cache_keys"][first["id"]] == embedding_cache_key(
        MODEL, first["question"], DIMENSIONS
    )


def test_inputs_and_returned_questions_do_not_share_mutable_state(tmp_path: Path):
    data = golden_set()
    frozen = freeze_manifest()
    before_data = deepcopy(data)
    before_frozen = deepcopy(frozen)

    prepared = prepare(tmp_path, golden_set=data, freeze_manifest=frozen)
    prepared["questions"][0]["question"] = "changed"

    assert data == before_data
    assert frozen == before_frozen


@pytest.mark.parametrize(
    "mutate",
    [
        lambda value: value["development"].pop(),
        lambda value: value["reserved"].pop(),
        lambda value: value["development"].__setitem__(
            0, question("reserved-001")
        ),
        lambda value: value["reserved"].__setitem__(0, question("seed-001")),
    ],
)
def test_rejects_wrong_split_size_or_question_identity(tmp_path: Path, mutate):
    data = golden_set()
    mutate(data)

    with pytest.raises(ValueError):
        prepare(tmp_path, golden_set=data)


@pytest.mark.parametrize(
    "manifest",
    [
        {"schema_version": "wrong", "audit": {"dataset_version": 1, "fingerprint": "x"}},
        {
            "schema_version": "golden-set-freeze.v1",
            "audit": {"dataset_version": 2, "fingerprint": "x"},
        },
    ],
)
def test_rejects_wrong_freeze_schema_or_dataset_version(tmp_path: Path, manifest):
    with pytest.raises(ValueError):
        prepare(tmp_path, freeze_manifest=manifest)


@pytest.mark.parametrize("invalid", [True, 0, -1, 1.5, 1537])
def test_dimensions_must_be_an_integer_from_one_to_1536(tmp_path: Path, invalid):
    with pytest.raises(ValueError):
        prepare(tmp_path, dimensions=invalid)


def test_corrupt_cached_vector_is_an_error_not_a_cache_miss(tmp_path: Path):
    data = golden_set()
    first = data["development"][0]
    key = embedding_cache_key(MODEL, first["question"], DIMENSIONS)
    (tmp_path / f"{key}.json").write_text("{}", encoding="utf-8")

    with pytest.raises(ValueError):
        prepare(tmp_path, golden_set=data)
