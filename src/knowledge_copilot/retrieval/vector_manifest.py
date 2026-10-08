import hashlib
import json
import sys
from importlib.metadata import version
from pathlib import Path

from knowledge_copilot.retrieval.api_usage import EMBEDDING_MODEL


def vector_input_manifest(
    root: Path,
    strategy: str,
    dimensions: int = 1536,
) -> dict[str, object]:
    """Build the vector index input manifest and its deterministic fingerprint.

    Hash the current contents of the required data, manifests, configuration,
    and code files, including files listed in the source and retrieval
    manifests. Deduplicate their paths and use repository-relative paths with
    forward slashes as keys. Fingerprint the canonical JSON representation of
    the input metadata, including the embedding and index settings.

    Args:
        root: Repository root containing the required files.
        strategy: Retrieval-unit strategy, either "a" or "b".
        dimensions: Embedding dimensions, an integer from 1 to 1536.
            Defaults to 1536. Booleans are not accepted.

    Returns:
        A dictionary containing the hexadecimal SHA-256 ``input_fingerprint``
        and the ``inputs`` metadata used to compute it.

    Raises:
        ValueError: If the strategy or dimensions are invalid, or a manifest
            contains invalid JSON.
        OSError: If a required file cannot be read.
        KeyError: If a manifest is missing a required input key.
    """

    # Validations
    if strategy not in ("a", "b"):
        raise ValueError("Strategy must be 'a' or 'b'")

    if (
        isinstance(dimensions, bool)
        or not isinstance(dimensions, int)
        or not 1 <= dimensions <= 1536
    ):
        raise ValueError("dimensions must be an integer between 1 and 1536")

    # Required files
    # Python files directly inside `src/knowledge_copilot/corpus`.
    folder = root / "src" / "knowledge_copilot" / "corpus"
    corpus_py_files = sorted(
        f.relative_to(root).as_posix()  # Relative path with forward slashes.
        for f in folder.glob("*.py")
    )

    # Code files listed in `retrieval_manifest["inputs"]["extractor_sha256"]`.
    retrieval_manifest = json.loads(
        (root / "data" / "derived" / "retrieval-units.v1.manifest.json").read_text(
            encoding="utf-8"
        )
    )
    retrieval_files = [
        file for file in retrieval_manifest["inputs"]["extractor_sha256"]
    ]

    # Original files in `data/raw` listed in `source_manifest["inputs"]["raw_sha256"]`.
    source_manifest = json.loads(
        (root / "data" / "derived" / "source-units.v1.manifest.json").read_text(
            encoding="utf-8"
        )
    )
    source_files = [
        f"data/raw/{file}" for file in source_manifest["inputs"]["raw_sha256"]
    ]

    files = (
        "docs/corpus-manifest.md",
        "uv.lock",
        "data/derived/source-units.v1.jsonl",
        "data/derived/source-units.v1.manifest.json",
        "data/derived/retrieval-units.v1.manifest.json",
        f"data/derived/retrieval-units.{strategy}.v1.jsonl",
        "scripts/build_source_units.py",
        "scripts/build_retrieval_units.py",
        "src/knowledge_copilot/retrieval/embeddings.py",
        "src/knowledge_copilot/retrieval/vector_index.py",
        "src/knowledge_copilot/retrieval/vector_manifest.py",
        "src/knowledge_copilot/retrieval/api_usage.py",
        *corpus_py_files,
        *retrieval_files,
        *source_files,
        "configs/vector-index.v1.json",
        "scripts/build_vector_indexes.py",
    )

    # Deduplicate paths and use relative paths with forward slashes as keys.
    deduplicated_paths = list(dict.fromkeys(files))

    # Compute current hashes without copying the hashes stored in the manifests.
    files_sha256 = {
        relative: hashlib.sha256((root / relative).read_bytes()).hexdigest()
        for relative in deduplicated_paths
    }

    # Build the inputs dictionary.
    inputs = {
        "schema_version": "vector-index.v1",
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
        "files_sha256": files_sha256,
    }

    # Fingerprint and result
    canonical = json.dumps(
        inputs,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")

    return {
        "input_fingerprint": hashlib.sha256(canonical).hexdigest(),
        "inputs": inputs,
    }


def validate_derived_inputs(root: Path) -> None:
    """Reject stale derived artifacts without writing or rebuilding any files."""
    source_path = "data/derived/source-units.v1.manifest.json"
    retrieval_path = "data/derived/retrieval-units.v1.manifest.json"
    source_manifest = json.loads((root / source_path).read_text(encoding="utf-8"))
    retrieval_manifest = json.loads((root / retrieval_path).read_text(encoding="utf-8"))

    for relative_path, manifest in (
        (source_path, source_manifest),
        (retrieval_path, retrieval_manifest),
    ):
        inputs = manifest["inputs"]
        # Verify the fingerprint of each manifest's canonical inputs.
        canonical = json.dumps(
            inputs, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        _validate_value(
            hashlib.sha256(canonical).hexdigest(),
            manifest["input_fingerprint"],
            f"{relative_path}: input_fingerprint",
        )

        # Verify that the dependency lockfile has not changed.
        _validate_file_hash(root, "uv.lock", inputs["uv_lock_sha256"])

        # Verify that the current Python version matches the build environment.
        _validate_value(
            ".".join(map(str, sys.version_info[:3])),
            inputs["python_version"],
            f"{relative_path}: python_version",
        )

        # Verify every extractor code file recorded in the manifest.
        for extractor_path, expected_hash in inputs["extractor_sha256"].items():
            _validate_file_hash(root, extractor_path, expected_hash)

    source_inputs = source_manifest["inputs"]
    # Verify that the corpus manifest used for source extraction is unchanged.
    _validate_file_hash(
        root, "docs/corpus-manifest.md", source_inputs["corpus_manifest_sha256"]
    )

    # Verify every original corpus file recorded in the source manifest.
    for raw_file, expected_hash in source_inputs["raw_sha256"].items():
        _validate_file_hash(root, f"data/raw/{raw_file}", expected_hash)

    # Verify that the installed PDF parser version matches the extraction version.
    _validate_value(
        version("pypdf"),
        source_inputs["pypdf_version"],
        f"{source_path}: pypdf_version",
    )

    source_output = source_manifest["output"]
    # Verify the Source Units JSONL against its declared output hash.
    _validate_file_hash(root, source_output["file"], source_output["sha256"])

    retrieval_inputs = retrieval_manifest["inputs"]
    # Verify the Source Units JSONL used to build Retrieval Units.
    _validate_file_hash(
        root,
        "data/derived/source-units.v1.jsonl",
        retrieval_inputs["source_units_sha256"],
    )

    # Verify the source manifest used to build Retrieval Units.
    _validate_file_hash(
        root, source_path, retrieval_inputs["source_units_manifest_sha256"]
    )

    # Verify the output JSONL hashes for both retrieval strategies.
    for strategy in ("a", "b"):
        output = retrieval_manifest["outputs"][strategy]
        _validate_file_hash(root, output["file"], output["sha256"])


def _validate_value(actual: object, expected: object, element: str) -> None:
    if actual != expected:
        raise ValueError(f"Derived inputs are stale: {element}; rebuild required")


def _validate_file_hash(root: Path, relative_path: str, expected: str) -> None:
    actual = hashlib.sha256((root / relative_path).read_bytes()).hexdigest()
    _validate_value(actual, expected, relative_path)
