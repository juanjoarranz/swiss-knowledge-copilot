import hashlib
import json
import sys
from importlib.metadata import version
from pathlib import Path

import pytest

from knowledge_copilot.retrieval.vector_manifest import validate_derived_inputs

SOURCE_MANIFEST = "data/derived/source-units.v1.manifest.json"
RETRIEVAL_MANIFEST = "data/derived/retrieval-units.v1.manifest.json"
INPUT_FILES = (
    "uv.lock",
    "docs/corpus-manifest.md",
    "data/raw/original.fr.html",
    "scripts/build_source_units.py",
    "src/knowledge_copilot/corpus/ingest.py",
    "scripts/build_retrieval_units.py",
    "src/knowledge_copilot/retrieval/fragmentation.py",
    "data/derived/source-units.v1.jsonl",
    "data/derived/retrieval-units.a.v1.jsonl",
    "data/derived/retrieval-units.b.v1.jsonl",
)


def file_hash(root: Path, relative: str) -> str:
    return hashlib.sha256((root / relative).read_bytes()).hexdigest()


def write_manifest(root: Path, relative: str, manifest) -> None:
    canonical = json.dumps(
        manifest["inputs"], ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    manifest["input_fingerprint"] = hashlib.sha256(canonical).hexdigest()
    (root / relative).write_text(json.dumps(manifest), encoding="utf-8")


@pytest.fixture
def derived_root(tmp_path: Path) -> Path:
    for relative in INPUT_FILES:
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(relative, encoding="utf-8")

    common_inputs = {
        "uv_lock_sha256": file_hash(tmp_path, "uv.lock"),
        "python_version": ".".join(map(str, sys.version_info[:3])),
    }
    source = {
        "inputs": {
            **common_inputs,
            "corpus_manifest_sha256": file_hash(tmp_path, "docs/corpus-manifest.md"),
            "raw_sha256": {
                "original.fr.html": file_hash(tmp_path, "data/raw/original.fr.html")
            },
            "extractor_sha256": {
                relative: file_hash(tmp_path, relative) for relative in INPUT_FILES[3:5]
            },
            "pypdf_version": version("pypdf"),
            "schema_version": "source-units.v1",
        },
        "output": {
            "file": "data/derived/source-units.v1.jsonl",
            "sha256": file_hash(tmp_path, "data/derived/source-units.v1.jsonl"),
        },
    }
    write_manifest(tmp_path, SOURCE_MANIFEST, source)
    retrieval = {
        "inputs": {
            **common_inputs,
            "source_units_sha256": file_hash(tmp_path, source["output"]["file"]),
            "source_units_manifest_sha256": file_hash(tmp_path, SOURCE_MANIFEST),
            "extractor_sha256": {
                relative: file_hash(tmp_path, relative) for relative in INPUT_FILES[5:7]
            },
            "strategies": {"a": {"mode": "whole"}, "b": {"size": 1500}},
        },
        "outputs": {
            strategy: {
                "file": f"data/derived/retrieval-units.{strategy}.v1.jsonl",
                "sha256": file_hash(
                    tmp_path, f"data/derived/retrieval-units.{strategy}.v1.jsonl"
                ),
            }
            for strategy in ("a", "b")
        },
    }
    write_manifest(tmp_path, RETRIEVAL_MANIFEST, retrieval)
    return tmp_path


def test_validate_current_inputs_does_not_write(derived_root: Path):
    before = {
        path: path.read_bytes() for path in derived_root.rglob("*") if path.is_file()
    }

    assert validate_derived_inputs(derived_root) is None
    assert {
        path: path.read_bytes() for path in derived_root.rglob("*") if path.is_file()
    } == before


@pytest.mark.parametrize("relative", INPUT_FILES)
def test_changed_file_is_stale(derived_root: Path, relative: str):
    (derived_root / relative).write_text("changed", encoding="utf-8")

    with pytest.raises(ValueError, match="stale") as error:
        validate_derived_inputs(derived_root)
    assert relative in str(error.value)


@pytest.mark.parametrize(
    "relative", (*INPUT_FILES, SOURCE_MANIFEST, RETRIEVAL_MANIFEST)
)
def test_missing_file_is_not_wrapped(derived_root: Path, relative: str):
    (derived_root / relative).unlink()

    with pytest.raises(FileNotFoundError):
        validate_derived_inputs(derived_root)


@pytest.mark.parametrize("relative", (SOURCE_MANIFEST, RETRIEVAL_MANIFEST))
def test_changed_fingerprint_is_stale(derived_root: Path, relative: str):
    path = derived_root / relative
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["input_fingerprint"] = "wrong"
    path.write_text(json.dumps(manifest), encoding="utf-8")

    with pytest.raises(ValueError, match="stale") as error:
        validate_derived_inputs(derived_root)
    assert f"{relative}: input_fingerprint" in str(error.value)


@pytest.mark.parametrize(
    ("relative", "key", "element"),
    [
        (relative, key, element)
        for relative in (SOURCE_MANIFEST, RETRIEVAL_MANIFEST)
        for key, element in (
            ("uv_lock_sha256", "uv.lock"),
            ("python_version", "python_version"),
        )
    ]
    + [
        (SOURCE_MANIFEST, "pypdf_version", "pypdf_version"),
        (
            RETRIEVAL_MANIFEST,
            "source_units_sha256",
            "data/derived/source-units.v1.jsonl",
        ),
        (RETRIEVAL_MANIFEST, "source_units_manifest_sha256", SOURCE_MANIFEST),
    ],
)
def test_stale_inputs_with_valid_fingerprint(
    derived_root: Path, relative: str, key: str, element: str
):
    manifest = json.loads((derived_root / relative).read_text(encoding="utf-8"))
    manifest["inputs"][key] = "outdated"
    write_manifest(derived_root, relative, manifest)

    with pytest.raises(ValueError, match="stale") as error:
        validate_derived_inputs(derived_root)
    assert element in str(error.value)
