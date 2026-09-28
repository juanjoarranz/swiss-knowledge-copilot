"""Build the versioned Source Unit corpus and its reproducibility manifest."""

import hashlib
import json
import sys
from pathlib import Path

from pypdf import __version__ as pypdf_version

from knowledge_copilot.corpus.ingest import ingest_corpus
from knowledge_copilot.corpus.schema import SCHEMA_VERSION
from knowledge_copilot.corpus.storage import write_source_units

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
CORPUS_MANIFEST = ROOT / "docs/corpus-manifest.md"
OUTPUT = ROOT / "data/derived/source-units.v1.jsonl"
OUTPUT_MANIFEST = ROOT / "data/derived/source-units.v1.manifest.json"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    records = ingest_corpus(RAW, CORPUS_MANIFEST)

    code_paths = [
        *sorted((ROOT / "src/knowledge_copilot/corpus").glob("*.py")),
        Path(__file__).resolve(),
    ]
    inputs = {
        "schema_version": SCHEMA_VERSION,
        "corpus_manifest_sha256": sha256_file(CORPUS_MANIFEST),
        "raw_sha256": dict(
            sorted({record.raw_file: record.raw_sha256 for record in records}.items())
        ),
        "extractor_sha256": {
            path.relative_to(ROOT).as_posix(): sha256_file(path) for path in code_paths
        },
        "uv_lock_sha256": sha256_file(ROOT / "uv.lock"),
        "python_version": ".".join(map(str, sys.version_info[:3])),
        "pypdf_version": pypdf_version,
    }

    fingerprint_bytes = json.dumps(
        inputs, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    input_fingerprint = hashlib.sha256(fingerprint_bytes).hexdigest()

    output_sha256 = write_source_units(records, OUTPUT)
    derived_manifest = {
        "input_fingerprint": input_fingerprint,
        "inputs": inputs,
        "output": {
            "file": OUTPUT.relative_to(ROOT).as_posix(),
            "sha256": output_sha256,
            "source_units": len(records),
            "source_files": len(inputs["raw_sha256"]),
        },
    }
    OUTPUT_MANIFEST.write_text(
        json.dumps(derived_manifest, ensure_ascii=False, sort_keys=True, indent=2)
        + "\n",
        encoding="utf-8",
    )

    print(f"Source Units: {len(records)}")
    print(f"Source files: {len(inputs['raw_sha256'])}")
    print(f"Input fingerprint: {input_fingerprint}")
    print(f"JSONL SHA-256: {output_sha256}")
    print(f"Derived manifest: {OUTPUT_MANIFEST}")


if __name__ == "__main__":
    main()
