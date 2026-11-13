"""Build an isolated Corpus v2 with repaired Geneva two-column reading order."""

import hashlib
import json
import sys
from dataclasses import replace
from pathlib import Path

from pypdf import __version__ as pypdf_version

from knowledge_copilot.corpus.storage import read_source_units, write_source_units
from knowledge_copilot.corpus_v2.geneva import repair_geneva_source_units
from knowledge_copilot.retrieval.fragmentation import (
    fragment_source_a,
    fragment_source_b,
    validate_retrieval_units,
)
from knowledge_copilot.retrieval.storage import write_retrieval_units

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data/derived"
SOURCE_V1 = DERIVED / "source-units.v1.jsonl"
SOURCE_V1_MANIFEST = DERIVED / "source-units.v1.manifest.json"
RETRIEVAL_V1_MANIFEST = DERIVED / "retrieval-units.v1.manifest.json"
SOURCE_V2 = DERIVED / "source-units.v2.jsonl"
RETRIEVAL_A_V2 = DERIVED / "retrieval-units.a.v2.jsonl"
RETRIEVAL_B_V2 = DERIVED / "retrieval-units.b.v2.jsonl"
MANIFEST_V2 = DERIVED / "geneva-reading-order.v2.manifest.json"
RAW_PDF = ROOT / "data/raw/geneva-ai-charter.fr.pdf"
CORRECTED_IDS = (
    "geneva-ai-charter.fr#about",
    "geneva-ai-charter.fr#glossaire-8",
)


def sha256_file(path: Path) -> str:
    """Hash one existing build input or output."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha256(value: dict) -> str:
    """Fingerprint the deterministic manifest inputs."""
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def v2_retrieval_id(part):
    """Give v2 text distinct IDs without changing its source-unit Locator."""
    if part.retrieval_id.count(":v1:") != 1:
        raise ValueError(f"Unexpected Retrieval Unit ID: {part.retrieval_id}")
    return replace(part, retrieval_id=part.retrieval_id.replace(":v1:", ":v2:"))


def main() -> None:
    """Validate v1, repair two units, and write only new v2 artifacts."""
    # This validates every pinned v1 source/retrieval input without rewriting it.
    from knowledge_copilot.retrieval.vector_manifest import validate_derived_inputs

    validate_derived_inputs(ROOT)
    original = read_source_units(SOURCE_V1)
    corrected = repair_geneva_source_units(original, RAW_PDF)
    if len(corrected) != len(original):
        raise ValueError("Corpus v2 changed the Source Unit count")
    changed_ids = tuple(
        old.unit_id
        for old, new in zip(original, corrected, strict=True)
        if old.text != new.text
    )
    if changed_ids != CORRECTED_IDS:
        raise ValueError(f"Unexpected Corpus v2 changes: {changed_ids}")

    retrieval_a = [
        v2_retrieval_id(part)
        for source in corrected
        for part in fragment_source_a(source)
    ]
    retrieval_b = [
        v2_retrieval_id(part)
        for source in corrected
        for part in fragment_source_b(source, size=1500, overlap=200)
    ]
    validate_retrieval_units(corrected, retrieval_a)
    validate_retrieval_units(corrected, retrieval_b)

    source_sha = write_source_units(corrected, SOURCE_V2)
    retrieval_a_sha = write_retrieval_units(retrieval_a, RETRIEVAL_A_V2)
    retrieval_b_sha = write_retrieval_units(retrieval_b, RETRIEVAL_B_V2)
    inputs = {
        "schema_version": "geneva-reading-order.v2",
        "source_v1_sha256": sha256_file(SOURCE_V1),
        "source_v1_manifest_sha256": sha256_file(SOURCE_V1_MANIFEST),
        "retrieval_v1_manifest_sha256": sha256_file(RETRIEVAL_V1_MANIFEST),
        "raw_geneva_sha256": sha256_file(RAW_PDF),
        "code_sha256": {
            path.relative_to(ROOT).as_posix(): sha256_file(path)
            for path in (
                ROOT / "src/knowledge_copilot/corpus_v2/geneva.py",
                ROOT / "src/knowledge_copilot/retrieval/fragmentation.py",
                Path(__file__).resolve(),
            )
        },
        "python_version": ".".join(map(str, sys.version_info[:3])),
        "pypdf_version": pypdf_version,
        "strategies": {
            "a": {"mode": "whole"},
            "b": {"mode": "sliding_window", "size": 1500, "overlap": 200},
        },
    }
    manifest = {
        "input_fingerprint": canonical_sha256(inputs),
        "inputs": inputs,
        "changed_source_unit_ids": changed_ids,
        "outputs": {
            "sources": {
                "file": SOURCE_V2.relative_to(ROOT).as_posix(),
                "sha256": source_sha,
                "count": len(corrected),
            },
            "retrieval_a": {
                "file": RETRIEVAL_A_V2.relative_to(ROOT).as_posix(),
                "sha256": retrieval_a_sha,
                "count": len(retrieval_a),
            },
            "retrieval_b": {
                "file": RETRIEVAL_B_V2.relative_to(ROOT).as_posix(),
                "sha256": retrieval_b_sha,
                "count": len(retrieval_b),
            },
        },
    }
    MANIFEST_V2.write_text(
        json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Corpus v2 Source Units: {len(corrected)}")
    print(f"Corrected units: {', '.join(changed_ids)}")
    print(f"Retrieval Units A/B: {len(retrieval_a)}/{len(retrieval_b)}")
    print(f"Input fingerprint: {manifest['input_fingerprint']}")
    print(f"Manifest: {MANIFEST_V2.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
