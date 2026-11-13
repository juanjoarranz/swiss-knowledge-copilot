"""Fingerprint and validate the separately versioned Geneva-repaired indexes."""

import hashlib
import json
from pathlib import Path

from knowledge_copilot.retrieval.api_usage import EMBEDDING_MODEL
from knowledge_copilot.retrieval.vector_manifest import validate_derived_inputs

V2_MANIFEST = "data/derived/geneva-reading-order.v2.manifest.json"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_sha256(value: dict) -> str:
    encoded = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def validate_derived_inputs_v2(root: Path) -> dict:
    """Refuse v2 drift while preserving all frozen v1 integrity checks."""
    validate_derived_inputs(root)
    manifest = json.loads((root / V2_MANIFEST).read_text(encoding="utf-8"))
    inputs = manifest["inputs"]
    if inputs["schema_version"] != "geneva-reading-order.v2":
        raise ValueError("Unexpected Corpus v2 schema version")
    if _canonical_sha256(inputs) != manifest["input_fingerprint"]:
        raise ValueError("Corpus v2 input fingerprint mismatch")

    fixed_inputs = {
        "data/derived/source-units.v1.jsonl": inputs["source_v1_sha256"],
        "data/derived/source-units.v1.manifest.json": inputs[
            "source_v1_manifest_sha256"
        ],
        "data/derived/retrieval-units.v1.manifest.json": inputs[
            "retrieval_v1_manifest_sha256"
        ],
        "data/raw/geneva-ai-charter.fr.pdf": inputs["raw_geneva_sha256"],
        **inputs["code_sha256"],
    }
    for relative, expected in fixed_inputs.items():
        if _sha256(root / relative) != expected:
            raise ValueError(f"Corpus v2 input changed: {relative}")

    expected_ids = [
        "geneva-ai-charter.fr#about",
        "geneva-ai-charter.fr#glossaire-8",
    ]
    if manifest["changed_source_unit_ids"] != expected_ids:
        raise ValueError("Unexpected Corpus v2 changed Source Units")

    for output in manifest["outputs"].values():
        path = root / output["file"]
        if _sha256(path) != output["sha256"]:
            raise ValueError(f"Corpus v2 output changed: {output['file']}")
        if sum(1 for _ in path.open(encoding="utf-8")) != output["count"]:
            raise ValueError(f"Corpus v2 output count changed: {output['file']}")
    return manifest


def vector_input_manifest_v2(root: Path, strategy: str, dimensions: int) -> dict:
    """Bind one v2 vector index to exact text, code, config and model settings."""
    if strategy not in ("a", "b"):
        raise ValueError("Strategy must be 'a' or 'b'")
    if type(dimensions) is not int or not 1 <= dimensions <= 1536:
        raise ValueError("Embedding dimensions must be an integer from 1 to 1536")
    validate_derived_inputs_v2(root)
    files = [
        V2_MANIFEST,
        "data/derived/source-units.v2.jsonl",
        f"data/derived/retrieval-units.{strategy}.v2.jsonl",
        "configs/vector-index.v1.json",
        "src/knowledge_copilot/retrieval/vector_index.py",
        "src/knowledge_copilot/retrieval/embeddings.py",
        "src/knowledge_copilot/retrieval/api_usage.py",
        "src/knowledge_copilot/retrieval/vector_manifest_v2.py",
        "scripts/build_vector_indexes_v2.py",
    ]
    inputs = {
        "schema_version": "vector-index.v2",
        "strategy": strategy,
        "embedding": {
            "model": EMBEDDING_MODEL,
            "dimensions": dimensions,
            "encoding_format": "float",
        },
        "index": {
            "type": "IndexFlatIP",
            "metric": "inner_product",
            "normalization": "l2",
            "tie_break": "row_ascending",
        },
        "files_sha256": {relative: _sha256(root / relative) for relative in files},
    }
    return {"input_fingerprint": _canonical_sha256(inputs), "inputs": inputs}
