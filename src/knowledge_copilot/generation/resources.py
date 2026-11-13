import json

from knowledge_copilot.corpus.storage import read_source_units
from knowledge_copilot.retrieval.api_usage import EMBEDDING_MODEL
from knowledge_copilot.retrieval.bm25 import BM25Index
from knowledge_copilot.retrieval.vector_index import load_vector_bundle
from knowledge_copilot.retrieval.vector_manifest import (
    validate_derived_inputs,
    vector_input_manifest,
)
from knowledge_copilot.utils.validations import validate_int_notboolean_positive


def load_answer_resources(root, strategy, *, corpus_version="v1") -> dict:
    """Load and cross-validate every resource the generation pipeline needs.

    Reads the answer-time resources for one retrieval strategy and refuses to
    serve a mismatched or stale set. Provenance is verified first, then the
    vector configuration is validated, then the current expected input manifest
    is recomputed from the repository and compared with both the configuration
    and the on-disk bundle. Nothing is rebuilt or written.

    The vector index and the BM25 keyword index are built from the same loaded
    rows, so both share a single row order aligned with the vectors.

    Args:
        root: Repository root containing ``configs``, ``data/derived``, and the
            vector bundle directory for the requested strategy.
        strategy: Retrieval-unit strategy, either "a" or "b".
        corpus_version: ``v1`` for the frozen representation or ``v2`` for
            the separately fingerprinted Geneva reading-order repair.

    Returns:
        A dictionary containing ``sources_by_id`` (SourceUnit objects keyed by
        ``unit_id``, with duplicate IDs rejected), ``rows`` (row-aligned bundle
        metadata), ``keyword_index`` (BM25 index over the same rows),
        ``vector_index`` (FAISS IndexFlatIP), ``embedding_model``,
        ``embedding_dimensions``, and ``input_manifest`` (the recomputed
        expected manifest).

    Raises:
        ValueError: If the strategy or Corpus version is unknown, the vector configuration is
            invalid or does not match ``EMBEDDING_MODEL``, a source unit ID is
            duplicated, the configuration does not match the recomputed
            manifest, or the bundle fails its integrity or input checks.
        OSError: If a required file cannot be read.
    """

    # Keep the original v1 bundle available for frozen historical attempts.
    if strategy not in ("a", "b"):
        raise ValueError(f"strategy must be 'a' or 'b', got {strategy!r}")
    if corpus_version not in ("v1", "v2"):
        raise ValueError(f"corpus_version must be 'v1' or 'v2', got {corpus_version!r}")

    if corpus_version == "v1":
        validate_derived_inputs(root)
        source_path = root / "data/derived/source-units.v1.jsonl"
        expected_manifest = vector_input_manifest
    else:
        from knowledge_copilot.retrieval.vector_manifest_v2 import (
            validate_derived_inputs_v2,
            vector_input_manifest_v2,
        )

        validate_derived_inputs_v2(root)
        source_path = root / "data/derived/source-units.v2.jsonl"
        expected_manifest = vector_input_manifest_v2

    config = json.loads(
        (root / "configs/vector-index.v1.json").read_text(encoding="utf-8")
    )

    # read and validate the vector configuration
    if config["schema_version"] != "vector-build.v1":
        raise ValueError(
            "vector_config['schema_version'] must be 'vector-build.v1', "
            f"got {config['schema_version']!r}"
        )

    embedding = config.get("embedding")
    if embedding is None or not isinstance(embedding, dict):
        raise ValueError(
            "vector_config['embedding'] must be provided and be a dictionary"
        )

    if embedding.get("model") is None or embedding.get("model") != EMBEDDING_MODEL:
        raise ValueError(
            "vector_config['embedding']['model'] must match EMBEDDING_MODEL "
            f"({EMBEDDING_MODEL!r}), got {embedding.get('model')!r}"
        )

    embedding_dimensions = embedding.get("dimensions")
    if embedding_dimensions is None:
        raise ValueError("vector_config['embedding']['dimensions'] must be provided")
    validate_int_notboolean_positive(embedding_dimensions)
    if not (1 <= embedding_dimensions <= 1536):
        raise ValueError(
            "vector_config['embedding']['dimensions'] must be an integer between 1 and 1536, "
            f"got {embedding_dimensions!r}"
        )
    embedding_encoding_format = embedding.get("encoding_format")
    if embedding_encoding_format is None or embedding_encoding_format != "float":
        raise ValueError(
            "vector_config['embedding']['encoding_format'] must be 'float', "
            f"got {embedding_encoding_format!r}"
        )

    # Both versions retain stable Source Unit IDs and Locators.
    # Build `sources_by_id` using `source.unit_id` as the key and the `SourceUnit` object as the value.
    # Reject duplicate IDs with `ValueError` to avoid silently overwriting a source.
    sources = read_source_units(source_path)
    sources_by_id = {}
    for source in sources:
        unit_id = source.unit_id
        if unit_id in sources_by_id:
            raise ValueError(f"duplicate source unit_id: {unit_id!r}")
        sources_by_id[unit_id] = source

    # Compute the expected manifest via `vector_input_manifest(root, strategy, dimensions)`.
    # Check that `config["index"]` matches `manifest["inputs"]["index"]`; raise `ValueError` if they differ.
    manifest = expected_manifest(root, strategy, embedding_dimensions)
    if config["index"] != manifest["inputs"]["index"]:
        raise ValueError(
            "config['index'] must match manifest['inputs']['index'], "
            f"got {config['index']!r}, expected {manifest['inputs']['index']!r}"
        )

    # Load the vector bundle via `load_vector_bundle`
    vector_index, rows = load_vector_bundle(
        root / f"data/derived/vector-index.{strategy}.{corpus_version}",
        expected_input_manifest=manifest,
    )

    # Prepare BM25 with the same loaded rows
    bm25_index = BM25Index({row["retrieval_id"]: row["text"] for row in rows})

    return {
        "sources_by_id": sources_by_id,
        "rows": rows,
        "keyword_index": bm25_index,
        "vector_index": vector_index,
        "embedding_model": embedding["model"],
        "embedding_dimensions": embedding_dimensions,
        "input_manifest": manifest,
    }
