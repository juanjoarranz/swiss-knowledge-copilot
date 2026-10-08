import hashlib
import json
from pathlib import Path
from unittest.mock import Mock

import faiss
import pytest

from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.retrieval.fragmentation import fragment_source_b
from knowledge_copilot.retrieval.vector_index import (
    build_vector_index,
    build_vector_rows,
    load_vector_bundle,
    save_vector_bundle,
    search_vector_index,
)


def input_manifest(strategy: str = "b"):
    inputs = {
        "schema_version": "vector-index.v1",
        "strategy": strategy,
        "embedding": {
            "model": "text-embedding-3-small",
            "dimensions": 2,
            "encoding_format": "float",
        },
        "index": {
            "type": "IndexFlatIP",
            "metric": "inner_product",
            "normalization": "l2",
            "tie_break": "row_ascending",
        },
        "files_sha256": {},
    }
    canonical = json.dumps(
        inputs,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return {
        "inputs": inputs,
        "input_fingerprint": hashlib.sha256(canonical).hexdigest(),
    }


@pytest.fixture
def bundle(tmp_path: Path):
    source = SourceUnit(
        unit_id="synthetic:section:1",
        locator="section:1",
        text="alpha beta",
        raw_file="synthetic.html",
        raw_sha256="0" * 64,
        doc_id="synthetic",
        language="en",
        source_format="html",
        title="Synthetic document",
        publisher="Test publisher",
        canonical_url="https://example.test/synthetic",
        authority="Test authority",
        fetch_date="2026-01-01",
        source_version="v1",
        source_date_kind="published",
        source_date_value="2026-01-01",
        source_date_precision="day",
        pdf_page_start=None,
        pdf_page_end=None,
    )
    units = fragment_source_b(source, size=6, overlap=2)
    rows = build_vector_rows([source], units)
    index = build_vector_index([[1.0, 0.0], [0.0, 1.0]])
    manifest = input_manifest()
    directory = tmp_path / "bundle"
    save_vector_bundle(directory, index, rows, manifest)
    return directory, index, rows, manifest


def test_search_resolves_ties_and_filters_before_top_k():
    index = build_vector_index(
        [
            [1.0, 0.0],
            [0.0, 1.0],
            [1.0, 1.0],
            [1.0, 0.0],
        ]
    )

    results = search_vector_index(index, [1.0, 0.0], k=3)
    assert [row for row, score in results] == [0, 3, 2]

    filtered = search_vector_index(
        index,
        [1.0, 0.0],
        k=1,
        eligible_rows={1, 2},
    )
    assert [row for row, score in filtered] == [2]
    assert search_vector_index(index, [1.0, 0.0], eligible_rows=set()) == []


def test_bundle_reload_preserves_search_and_provenance(bundle):
    directory, index, rows, manifest = bundle

    loaded_index, loaded_rows = load_vector_bundle(directory, manifest)

    assert loaded_rows == rows
    assert search_vector_index(loaded_index, [1.0, 0.0]) == search_vector_index(
        index, [1.0, 0.0]
    )

    for row in loaded_rows:
        assert row["source"]["unit_id"] == row["source_unit_id"]
        assert row["source"]["canonical_url"] == "https://example.test/synthetic"


@pytest.mark.parametrize("filename", ["index.faiss", "rows.json"])
def test_modified_bundle_file_is_rejected_before_faiss(
    bundle,
    monkeypatch: pytest.MonkeyPatch,
    filename: str,
):
    directory, _, _, manifest = bundle
    path = directory / filename
    path.write_bytes(path.read_bytes() + b" ")

    read_index = Mock(side_effect=AssertionError("FAISS must not read corrupt data"))
    monkeypatch.setattr(faiss, "read_index", read_index)

    with pytest.raises(ValueError):
        load_vector_bundle(directory, manifest)

    read_index.assert_not_called()


def test_bundle_rejects_a_different_strategy(bundle):
    directory, _, _, _ = bundle

    with pytest.raises(ValueError, match="stale"):
        load_vector_bundle(directory, input_manifest("a"))
