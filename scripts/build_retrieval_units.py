"""Build the versioned Retrieval Units (strategies A and B) from Source Units."""

import hashlib
import json
import sys
from pathlib import Path

from knowledge_copilot.corpus.storage import read_source_units
from knowledge_copilot.retrieval.fragmentation import (
    fragment_source_a,
    fragment_source_b,
    validate_retrieval_units,
)
from knowledge_copilot.retrieval.storage import write_retrieval_units

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_SOURCES = ROOT / "data/derived/source-units.v1.jsonl"
OUTPUT_SOURCES_MANIFEST = ROOT / "data/derived/source-units.v1.manifest.json"
OUTPUT_A = ROOT / "data/derived/retrieval-units.a.v1.jsonl"
OUTPUT_B = ROOT / "data/derived/retrieval-units.b.v1.jsonl"
OUTPUT_MANIFEST = ROOT / "data/derived/retrieval-units.v1.manifest.json"

# Strategy B parameters. Kept as module-level constants so the fingerprinted
# configuration in the manifest matches what is actually executed.
B_SIZE = 1500
B_OVERLAP = 200


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    # 1) Guard: refuse to build on a Source Unit file that has drifted from its
    #    manifest. Re-ingest instead so input/output hashes stay aligned.
    manifest = json.loads(OUTPUT_SOURCES_MANIFEST.read_text(encoding="utf-8"))
    expected_sha256 = manifest["output"]["sha256"]
    actual_sha256 = sha256_file(OUTPUT_SOURCES)
    if actual_sha256 != expected_sha256:
        raise SystemExit(
            "Source Units file does not match its declared output.sha256.\n"
            f"  expected: {expected_sha256}\n"
            f"  actual:   {actual_sha256}\n"
            f"Re-run scripts/build_source_units.py to regenerate both files."
        )

    # 2) Read Source Units and build both strategies.
    sources = read_source_units(OUTPUT_SOURCES)
    parts_a = [part for source in sources for part in fragment_source_a(source)]
    parts_b = [
        part
        for source in sources
        for part in fragment_source_b(source, size=B_SIZE, overlap=B_OVERLAP)
    ]

    # 3) Validate both strategies before writing.
    validate_retrieval_units(sources, parts_a)
    validate_retrieval_units(sources, parts_b)

    # 4) Write both JSONL files atomically (deterministic by retrieval_id).
    sha_a = write_retrieval_units(parts_a, OUTPUT_A)
    sha_b = write_retrieval_units(parts_b, OUTPUT_B)

    # 5) Build reproducibility manifest: hash every input that could change the
    #    output, then snapshot the outputs themselves.
    code_paths = {
        "scripts/build_retrieval_units.py": Path(__file__).resolve(),
        "src/knowledge_copilot/retrieval/fragmentation.py": (
            ROOT / "src/knowledge_copilot/retrieval/fragmentation.py"
        ),
        "src/knowledge_copilot/retrieval/storage.py": (
            ROOT / "src/knowledge_copilot/retrieval/storage.py"
        ),
    }
    inputs = {
        "source_units_sha256": sha256_file(OUTPUT_SOURCES),
        "source_units_manifest_sha256": sha256_file(OUTPUT_SOURCES_MANIFEST),
        "extractor_sha256": {
            relative: sha256_file(path) for relative, path in code_paths.items()
        },
        "uv_lock_sha256": sha256_file(ROOT / "uv.lock"),
        "python_version": ".".join(map(str, sys.version_info[:3])),
        "strategies": {
            "a": {"mode": "whole"},
            "b": {"mode": "sliding_window", "size": B_SIZE, "overlap": B_OVERLAP},
        },
    }

    fingerprint_bytes = json.dumps(
        inputs, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    input_fingerprint = hashlib.sha256(fingerprint_bytes).hexdigest()

    derived_manifest = {
        "input_fingerprint": input_fingerprint,
        "inputs": inputs,
        "outputs": {
            "a": {
                "file": OUTPUT_A.relative_to(ROOT).as_posix(),
                "sha256": sha_a,
                "retrieval_units": len(parts_a),
            },
            "b": {
                "file": OUTPUT_B.relative_to(ROOT).as_posix(),
                "sha256": sha_b,
                "retrieval_units": len(parts_b),
            },
        },
    }
    OUTPUT_MANIFEST.write_text(
        json.dumps(derived_manifest, ensure_ascii=False, sort_keys=True, indent=2)
        + "\n",
        encoding="utf-8",
    )

    # 6) Report.
    print(f"Source Units: {len(sources)}")
    print(f"Strategy A units: {len(parts_a)}")
    print(f"  file:  {OUTPUT_A.relative_to(ROOT).as_posix()}")
    print(f"  sha256: {sha_a}")
    print(f"Strategy B units: {len(parts_b)}")
    print(f"  file:  {OUTPUT_B.relative_to(ROOT).as_posix()}")
    print(f"  sha256: {sha_b}")
    print(f"Input fingerprint: {input_fingerprint}")
    print(f"Derived manifest: {OUTPUT_MANIFEST.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
