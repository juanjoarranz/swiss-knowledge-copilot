"""Local resource loading with isolated manifest and FAISS loader boundaries.

Configuration and Source Units use real temporary files. Existing integrity
validators and the bundle loader are mocked: their own tests cover their
internals. No provider client or reranker is needed for this contract.
"""

import json
from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock, sentinel

import pytest

from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.corpus.storage import write_source_units
from knowledge_copilot.generation import resources
from knowledge_copilot.retrieval import vector_manifest_v2
from knowledge_copilot.retrieval.api_usage import EMBEDDING_MODEL
from knowledge_copilot.retrieval.vector_index import load_vector_bundle
from knowledge_copilot.retrieval.vector_manifest import (
    validate_derived_inputs,
    vector_input_manifest,
)


@pytest.fixture
def project(tmp_path, monkeypatch):
    root = tmp_path / "project"
    (root / "configs").mkdir(parents=True)
    (root / "data/derived").mkdir(parents=True)
    config = {
        "schema_version": "vector-build.v1",
        "embedding": {
            "model": EMBEDDING_MODEL, "dimensions": 2, "encoding_format": "float",
        },
        "index": {
            "type": "IndexFlatIP", "metric": "inner_product",
            "normalization": "l2", "tie_break": "row_ascending",
        },
    }
    config_path = root / "configs/vector-index.v1.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")
    first = SourceUnit(
        unit_id="demo.en#one", locator="demo#one",
        text="Transparency is required.", raw_file="demo.en.pdf", raw_sha256="a" * 64,
        doc_id="demo", language="en", source_format="pdf",
        title="Synthetic Source", publisher="Example Publisher",
        canonical_url="https://example.org/demo.en.pdf",
        authority="unofficial_translation", fetch_date="2026-09-04",
        source_version="2025", source_date_kind="published",
        source_date_value="2025", source_date_precision="year",
        pdf_page_start=4, pdf_page_end=6,
    )
    second = replace(
        first, unit_id="demo.fr#one", text="La transparence est requise.",
        language="fr", raw_file="demo.fr.pdf", raw_sha256="b" * 64,
        canonical_url="https://example.org/demo.fr.pdf", authority="official",
    )
    sources = [first, second]
    source_path = root / "data/derived/source-units.v1.jsonl"
    write_source_units(sources, source_path)
    rows = [
        {
            "row": i, "retrieval_id": f"r{i}", "source_unit_id": source.unit_id,
            "doc_id": source.doc_id, "language": source.language,
            "locator": source.locator, "text": source.text,
            "char_start": 0, "char_end": len(source.text),
            "source": {"publisher": source.publisher},
        }
        for i, source in enumerate(sources)
    ]
    manifest = {
        "input_fingerprint": "f" * 64,
        "inputs": {
            "strategy": "a", "embedding": deepcopy(config["embedding"]),
            "index": deepcopy(config["index"]),
        },
    }
    events = []

    def validate(root):
        events.append("validated")

    def load(directory, expected_input_manifest):
        assert events and events[0] == "validated"
        events.append("bundle_loaded")
        return sentinel.vector_index, rows

    guard = Mock(spec=validate_derived_inputs, side_effect=validate)
    make_manifest = Mock(spec=vector_input_manifest, return_value=manifest)
    load_bundle = Mock(spec=load_vector_bundle, side_effect=load)
    monkeypatch.setattr(resources, "validate_derived_inputs", guard)
    monkeypatch.setattr(resources, "vector_input_manifest", make_manifest)
    monkeypatch.setattr(resources, "load_vector_bundle", load_bundle)
    return SimpleNamespace(
        root=root, config=config, config_path=config_path,
        sources=sources, source_path=source_path, rows=rows, manifest=manifest,
        guard=guard, make_manifest=make_manifest, load_bundle=load_bundle,
    )


@pytest.mark.parametrize("strategy", ["a", "b"])
def test_loads_only_the_requested_strategy_against_its_current_manifest(project, strategy):
    project.manifest["inputs"]["strategy"] = strategy
    result = resources.load_answer_resources(project.root, strategy)
    project.guard.assert_called_once_with(project.root)
    project.make_manifest.assert_called_once_with(project.root, strategy, 2)
    project.load_bundle.assert_called_once_with(
        project.root / f"data/derived/vector-index.{strategy}.v1", project.manifest,
    )
    assert result["rows"] is project.rows
    assert result["vector_index"] is sentinel.vector_index
    assert result["embedding_model"] == EMBEDDING_MODEL
    assert result["embedding_dimensions"] == 2
    assert result["input_manifest"] == project.manifest


def test_source_lookup_contains_sourceunit_objects_with_original_text_and_metadata(project):
    result = resources.load_answer_resources(project.root, "a")
    assert result["sources_by_id"] == {source.unit_id: source for source in project.sources}
    for source in result["sources_by_id"].values():
        assert isinstance(source, SourceUnit)
        assert source.fetch_date == "2026-09-04"
        assert source.source_date_precision == "year"
        assert (source.pdf_page_start, source.pdf_page_end) == (4, 6)


def test_v2_resource_loading_uses_separate_sources_and_vector_bundle(
    project, monkeypatch
):
    source_v2 = project.root / "data/derived/source-units.v2.jsonl"
    write_source_units(project.sources, source_v2)
    integrity = Mock(return_value={})
    manifest = Mock(return_value=project.manifest)
    bundle = Mock(return_value=(sentinel.vector_index, project.rows))
    monkeypatch.setattr(vector_manifest_v2, "validate_derived_inputs_v2", integrity)
    monkeypatch.setattr(vector_manifest_v2, "vector_input_manifest_v2", manifest)
    monkeypatch.setattr(resources, "load_vector_bundle", bundle)

    result = resources.load_answer_resources(project.root, "a", corpus_version="v2")

    integrity.assert_called_once_with(project.root)
    manifest.assert_called_once_with(project.root, "a", 2)
    bundle.assert_called_once_with(
        project.root / "data/derived/vector-index.a.v2",
        expected_input_manifest=project.manifest,
    )
    assert result["sources_by_id"] == {
        source.unit_id: source for source in project.sources
    }


def test_bm25_is_built_from_the_same_complete_rows_as_the_vector_bundle(project):
    result = resources.load_answer_resources(project.root, "a")
    keyword_index = result["keyword_index"]
    assert set(keyword_index.term_frequencies) == {row["retrieval_id"] for row in project.rows}
    scores = keyword_index.score("Transparency")
    assert scores["r0"] > 0
    assert scores["r1"] == 0


def test_paths_are_based_on_the_given_root_rather_than_the_working_directory(project, tmp_path, monkeypatch):
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    result = resources.load_answer_resources(project.root, "a")
    assert result["sources_by_id"][project.sources[0].unit_id] == project.sources[0]


def test_loading_does_not_modify_files_or_loaded_rows(project):
    before_files = {p.relative_to(project.root): p.read_bytes() for p in project.root.rglob("*") if p.is_file()}
    before_rows = deepcopy(project.rows)
    resources.load_answer_resources(project.root, "a")
    after_files = {p.relative_to(project.root): p.read_bytes() for p in project.root.rglob("*") if p.is_file()}
    assert before_files == after_files
    assert project.rows == before_rows


@pytest.mark.parametrize("strategy", ["c", None, True])
def test_invalid_strategy_is_rejected_before_loading(project, strategy):
    with pytest.raises(ValueError):
        resources.load_answer_resources(project.root, strategy)
    project.guard.assert_not_called()
    project.make_manifest.assert_not_called()
    project.load_bundle.assert_not_called()


def test_stale_derived_inputs_stop_loading_without_rebuilding_or_bypassing_checks(project):
    error = ValueError("Stale derived inputs")
    project.guard.side_effect = error
    with pytest.raises(ValueError) as exc:
        resources.load_answer_resources(project.root, "a")
    assert exc.value is error
    project.make_manifest.assert_not_called()
    project.load_bundle.assert_not_called()


@pytest.mark.parametrize(
    "case",
    ["schema", "missing_embedding", "model", "zero_dimensions", "boolean_dimensions",
     "too_many_dimensions", "fractional_dimensions", "encoding", "index_settings"],
)
def test_invalid_embedding_or_index_configuration_is_rejected_before_bundle_loading(project, case):
    config = deepcopy(project.config)
    if case == "schema":
        config["schema_version"] = "unknown"
    elif case == "missing_embedding":
        del config["embedding"]
    elif case == "model":
        config["embedding"]["model"] = "another-model"
    elif case == "zero_dimensions":
        config["embedding"]["dimensions"] = 0
    elif case == "boolean_dimensions":
        config["embedding"]["dimensions"] = True
    elif case == "too_many_dimensions":
        config["embedding"]["dimensions"] = 1537
    elif case == "fractional_dimensions":
        config["embedding"]["dimensions"] = 2.5
    elif case == "encoding":
        config["embedding"]["encoding_format"] = "base64"
    else:
        config["index"]["normalization"] = "none"
    project.config_path.write_text(json.dumps(config), encoding="utf-8")
    with pytest.raises(ValueError):
        resources.load_answer_resources(project.root, "a")
    project.load_bundle.assert_not_called()


def test_duplicate_source_unit_ids_are_not_silently_overwritten(project):
    duplicate = replace(project.sources[0], text="Different text for the same identifier.")
    write_source_units(project.sources + [duplicate], project.source_path)
    with pytest.raises(ValueError):
        resources.load_answer_resources(project.root, "a")


def test_missing_source_file_is_reported_without_creating_a_replacement(project):
    project.source_path.unlink()
    with pytest.raises(OSError):
        resources.load_answer_resources(project.root, "a")
    assert not project.source_path.exists()


def test_invalid_vector_bundle_error_propagates_without_an_automatic_rebuild(project):
    error = ValueError("Vector bundle mismatch")
    project.load_bundle.side_effect = error
    with pytest.raises(ValueError) as exc:
        resources.load_answer_resources(project.root, "a")
    assert exc.value is error
