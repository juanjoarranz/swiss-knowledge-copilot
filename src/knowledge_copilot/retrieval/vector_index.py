import hashlib
import json
import os
from dataclasses import asdict
from pathlib import Path

import faiss
import numpy as np

from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.retrieval.fragmentation import (
    RetrievalUnit,
    validate_retrieval_units,
)


def normalized_matrix(embeddings: list[list[float]]) -> np.ndarray:
    """Convert embeddings into a contiguous matrix of unit-length row vectors.

    Args:
        embeddings: A non-empty list of equal-length, non-empty embedding
            vectors containing finite values and having non-zero L2 norms.

    Returns:
        A C-contiguous float32 array of shape (number of embeddings, vector
        dimension), with each row normalized to an L2 norm of one.

    Raises:
        ValueError: If embeddings are None or empty, cannot form a rectangular
            numeric matrix, contain empty vectors or non-finite values, or
            include a vector with zero norm after conversion to float32.
    """

    # validate embeddings are not empty
    if embeddings is None or len(embeddings) == 0:
        raise ValueError("Embeddings must not be empty")

    matrix = np.asarray(embeddings, dtype=np.float32)

    # shape[1] is the dimension of vectors/embeddings
    if matrix.ndim != 2 or matrix.shape[1] == 0:
        raise ValueError(
            "Embeddings must be a two-dimensional matrix with non-empty vectors"
        )

    if not np.isfinite(matrix).all():
        raise ValueError("Embeddings must contain only finite values")

    # calculate the length of each vector (for later vector normalization)
    norms = np.linalg.norm(matrix.astype(np.float64), axis=1, keepdims=True)

    # check that all embedding vectors has a length greater than 0
    if np.any(norms == 0):
        raise ValueError("Embedding vectors must have non-zero norm")

    # vector normalization: each row vector to length 1 (with np matrix/norms)
    normalized_contiguos_matrix = np.ascontiguousarray(matrix / norms, dtype=np.float32)

    return normalized_contiguos_matrix


def build_vector_index(
    embeddings: list[list[float]],
) -> faiss.IndexFlatIP:
    """Build an exact inner-product index from normalized embeddings.

    Args:
        embeddings: A non-empty list of equal-length, non-empty vectors
            containing finite values and having non-zero L2 norms.

    Returns:
        A FAISS index containing unit-length vectors in input order.
        Inner-product scores correspond to cosine similarity.

    Raises:
        ValueError: If embeddings fail validation in normalized_matrix.
    """

    # 1. Normalize the embeddings with `normalized_matrix`.
    normalized_embeddings = normalized_matrix(embeddings)

    # 2. Create `faiss.IndexFlatIP` using the number of columns.
    dimension = normalized_embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    # 3. Add the matrix and return the index.
    index.add(normalized_embeddings)
    return index


def search_vector_index(
    index: faiss.IndexFlatIP,
    query_embedding: list[float],
    k: int = 5,
    eligible_rows: set[int] | None = None,  # `eligible_rows=None` allows all rows
    # Searching all rows allows filtering before selecting the top `k` results.
    # For this bounded corpus, this is a simple and exact implementation.
) -> list[tuple[int, float]]:
    """Return the highest-scoring eligible rows for a normalized query.

    Args:
        index: An inner-product index containing unit-length vectors.
        query_embedding: A non-empty vector of finite values with a non-zero
            L2 norm and the same dimension as the index.
        k: Maximum number of results; must be a positive, non-boolean integer.
        eligible_rows: Allowed zero-based row positions. None allows all rows;
            an empty set returns no results.

    Returns:
        Up to k (row, cosine similarity score) pairs, ordered by descending
        score and then ascending row position for ties. Returns an empty list
        when the index is empty or no rows are eligible.

    Raises:
        ValueError: If k is invalid, the query fails validation in
            normalized_matrix or has the wrong dimension, or an eligible
            row is a boolean, non-integer, or out of range.
    """

    # 1. Reject `k` if it is a boolean, not an integer, or less than one.
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k must be a positive integer, not a boolean.")

    # 2. Normalize the query with `normalized_matrix([query_embedding])`.
    normalized_query_embedding = normalized_matrix([query_embedding])

    # 3. Check that its dimensions match `index.d`.
    normalized_query_embedding_dimensions = normalized_query_embedding.shape[1]
    if normalized_query_embedding_dimensions != index.d:
        raise ValueError(
            f"Query Embedding dimensions do not match the index dimensions (it should be of {index.d} dimensions)"
        )

    # 4. If `eligible_rows` is provided, validate that each position is a
    # non-boolean integer within `0..index.ntotal-1`.
    # (Note: `eligible_rows` is a set of integers.)
    if eligible_rows is not None:
        for row in eligible_rows:
            if isinstance(row, bool) or not isinstance(row, int):
                # Keep ValueError consistent across eligible-row validation failures.
                raise ValueError(  # noqa: TRY004
                    "Eligible rows must be integer positions."
                )
            if not 0 <= row < index.ntotal:
                raise ValueError("Eligible row is outside the index.")

    # 5. If the index is empty, return `[]`.
    # An empty set returns no results. `set()` creates an empty set in Python;
    # `{}` creates an empty dictionary.
    if index.ntotal == 0 or eligible_rows == set():
        return []

    # 6. Search all rows with `index.search(normalized_query_embedding, index.ntotal)`.
    scores, rows = index.search(normalized_query_embedding, index.ntotal)

    # 7. Build `(row, score)` pairs using Python `int` and `float` values.
    # If an eligible set exists, keep only its rows.
    results = []
    for row, score in zip(rows[0], scores[0]):
        row = int(row)
        if row >= 0 and (eligible_rows is None or row in eligible_rows):
            results.append((row, float(score)))

    # 8. Sort by descending score and then ascending row for ties.
    results.sort(
        key=lambda result: (-result[1], result[0])
    )  # alternative calculation with same output

    # 9. Return the first `k` pairs.
    return results[:k]


def build_vector_rows(
    sources: list[SourceUnit],
    retrieval_units: list[RetrievalUnit],
) -> list[dict[str, object]]:
    """Build row-aligned records that join Retrieval Units to their Source Units.

    Each record contains the Retrieval Unit fields, a zero-based ``row`` index
    matching its position in the input list, and the matching Source Unit
    metadata. The Source Unit's ``text`` is omitted because the Retrieval Unit
    already carries it at the top level.

    Args:
        sources: Source Units that own the text referenced by the Retrieval
            Units. Must be non-empty and pass ID/provenance validation.
        retrieval_units: Retrieval Units to align. Must be non-empty, ordered
            as desired in the output, and pass ``validate_retrieval_units``.

    Returns:
        A list with one record per Retrieval Unit, in the same order as the
        input, each containing ``row``, the Retrieval Unit fields, and the
        Source Unit metadata under the ``source`` key. Never empty when it
        returns successfully, because empty inputs are rejected.

    Raises:
        ValueError: If either input is None or empty (preventing the
            preparation of metadata for an empty index), or if
            ``validate_retrieval_units`` detects duplicate IDs, unknown
            sources, mismatched provenance or text, out-of-range indices, or
            coverage gaps.
    """

    # 1. Reject missing or empty inputs so we never build rows for an empty index.
    if not sources or not retrieval_units:
        raise ValueError("Source Units and Retrieval Units must not be empty")

    # 2. Validate identifiers, provenance, text, and coverage.
    validate_retrieval_units(sources, retrieval_units)

    # 3. Index Source Units by `unit_id` for O(1) lookup per Retrieval Unit.
    sources_by_id = {source.unit_id: source for source in sources}

    # 4. Iterate the Retrieval Units in their original order, preserving it.
    retrieval_units_with_source_metadata = []
    for index, retrieval_unit in enumerate(retrieval_units):
        # 5. Build the row: retrieval fields plus joined source metadata.
        source = sources_by_id[retrieval_unit.source_unit_id]
        source_metadata = asdict(source)
        source_metadata.pop("text", None)  # `text` is already at the top level
        retrieval_units_with_source_metadata.append(
            {
                "row": index,
                **asdict(retrieval_unit),
                "source": source_metadata,
            }
        )

    return retrieval_units_with_source_metadata


def save_vector_bundle(
    directory: Path,
    index: faiss.IndexFlatIP,
    rows: list[dict[str, object]],  # retrieval_units_with_source_metadata
    input_manifest: dict[
        str, object
    ],  # vector index input manifest (created with vector_input_manifest())
) -> None:
    """Validate and save a vector index, aligned rows, and bundle manifest.

    Args:
        directory: New output directory to create, including missing parents.
            Must not already exist.
        index: A non-empty FAISS inner-product index.
        rows: One metadata dictionary per index vector, in index order. Each
            must have a non-boolean integer ``row`` equal to its position and
            a unique, non-blank string ``retrieval_id``.
        input_manifest: Input metadata containing ``inputs.embedding.dimensions``
            matching the index dimension and an ``input_fingerprint`` equal to
            the SHA-256 hash of the canonical UTF-8 JSON encoding of ``inputs``.

    Returns:
        None. Writes ``index.faiss``, ``rows.json``, and ``manifest.json``.
        The bundle manifest records index dimensions, row count, input metadata,
        and SHA-256 hashes of the index and row files. Each file is written via
        a temporary file and replaced individually; failures can leave a
        partially written bundle.

    Raises:
        ValueError: If the index is empty, rows fail alignment or identifier
            validation, manifest dimensions or fingerprint are invalid, or
            JSON serialization encounters non-finite numbers.
        TypeError: If the metadata contains values that cannot be JSON encoded.
        FileExistsError: If the output directory already exists.
        OSError: If directory creation or file operations fail.
    """

    # 1. Validate the inputs.
    # -------------------------------------------------------------------
    if (
        not isinstance(index, faiss.IndexFlatIP)
        or index.metric_type != faiss.METRIC_INNER_PRODUCT
    ):
        raise ValueError("Index must be an exact inner-product IndexFlatIP")

    if index.ntotal == 0:
        raise ValueError("The index should have 1 or more rows")

    # `len(rows) == index.ntotal`
    if len(rows) != index.ntotal:
        raise ValueError(
            f"rows length {len(rows)} does not match index.ntotal {index.ntotal}"
        )

    retrieval_ids = set()
    for position, row in enumerate(rows):
        if not isinstance(row, dict):
            # Keep ValueError consistent across bundle validation failures.
            raise ValueError(  # noqa: TRY004
                f"row at position {position} is not a dictionary: {type(row).__name__}"
            )

        # Each `row["row"]` must be a non-boolean integer equal to its position.
        # A missing key returns None, which fails validation with ValueError.
        int_row = row.get("row")
        if (
            isinstance(int_row, bool)
            or not isinstance(int_row, int)
            or int_row != position
        ):
            raise ValueError(
                f"row at position {position} has invalid 'row' value: {int_row!r}"
            )

        # Retrieval IDs must be unique, non-blank strings.
        retrieval_id = row.get("retrieval_id")
        if not isinstance(retrieval_id, str) or retrieval_id.strip() == "":
            raise ValueError(f"retrieval id {retrieval_id} must be a non empty string")

        if retrieval_id in retrieval_ids:
            raise ValueError(
                f"row at position {position} has duplicate retrieval_id: {retrieval_id!r}"
            )

        retrieval_ids.add(retrieval_id)

    # The embedding dimensions in the input manifest must match `index.d`.
    inputs = input_manifest.get("inputs")
    if not isinstance(inputs, dict):
        # Keep ValueError consistent across bundle validation failures.
        raise ValueError(  # noqa: TRY004
            f"input_manifest['inputs'] must be a dictionary; got {type(inputs).__name__}"
        )

    inputs_embedding = inputs.get("embedding")
    if not isinstance(inputs_embedding, dict):
        # Keep ValueError consistent across bundle validation failures.
        raise ValueError(  # noqa: TRY004
            f"input_manifest['inputs']['embedding'] must be a dictionary; got {type(inputs_embedding).__name__}"
        )

    inputs_embedding_dimensions = inputs_embedding.get("dimensions")
    if (
        isinstance(inputs_embedding_dimensions, bool)
        or not isinstance(inputs_embedding_dimensions, int)
        or not inputs_embedding_dimensions > 0
    ):
        raise ValueError(
            f"input_manifest['inputs']['embedding']['dimensions'] has an invalid value: {inputs_embedding_dimensions!r} (type: {type(inputs_embedding_dimensions).__name__})"
        )

    if inputs_embedding_dimensions != index.d:
        raise ValueError(
            f"input_manifest['inputs']['embedding']['dimensions'] must match index.d ({index.d}); got {inputs_embedding_dimensions!r}"
        )

    # The declared fingerprint must match the SHA-256 hash of the canonical
    # serialization of `input_manifest["inputs"]` using the same JSON options.
    input_fingerprint = input_manifest.get("input_fingerprint")
    canonical = json.dumps(
        input_manifest["inputs"],
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    if hashlib.sha256(canonical).hexdigest() != input_fingerprint:
        raise ValueError("Invalid vector index input manifest SHA-256 fingerprint")

    # 2. Create a new directory
    # -------------------------------------------------------------------
    # Serialize rows before creating the directory so serialization failures
    # do not leave an empty output directory.
    rows_json = json.dumps(
        rows,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")

    directory.mkdir(
        # parents=True, exist_ok=False
        parents=True,
        exist_ok=False,  # the existing directory can be reused
    )  # exist_ok=False -> raise a FileExistsError if the directory already exists

    # 3. Save the files
    # -------------------------------------------------------------------
    # index.faiss
    temporary_index = directory / "index.faiss.tmp"
    index_path = directory / "index.faiss"
    faiss.write_index(index, str(temporary_index))
    os.replace(temporary_index, index_path)

    # rows.json
    temporary_rows = directory / "rows.json.tmp"
    rows_path = directory / "rows.json"
    temporary_rows.write_bytes(rows_json)
    os.replace(temporary_rows, rows_path)

    # Calculate SHA-256 hashes of the bytes in both final output files.
    index_sha256 = hashlib.sha256(index_path.read_bytes()).hexdigest()
    rows_sha256 = hashlib.sha256(rows_json).hexdigest()

    # 4. Build and save the final vector bundle manifest.
    # -------------------------------------------------------------------
    vector_bundle_manifest = {
        "schema_version": "vector-bundle.v1",
        **input_manifest,
        "dimensions": index.d,
        "row_count": index.ntotal,
        "outputs": {
            "index": {
                "file": "index.faiss",
                "sha256": index_sha256,
            },
            "rows": {
                "file": "rows.json",
                "sha256": rows_sha256,
            },
        },
    }

    manifest_json = json.dumps(
        vector_bundle_manifest,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")

    temporary_manifest = directory / "manifest.json.tmp"
    manifest_path = directory / "manifest.json"
    temporary_manifest.write_bytes(manifest_json)
    os.replace(temporary_manifest, manifest_path)


def load_vector_bundle(
    directory: Path,
    expected_input_manifest: dict[str, object],
) -> tuple[faiss.IndexFlatIP, list[dict[str, object]]]:
    """Load a vector bundle after checking its integrity and input metadata.

    Args:
        directory: Bundle directory containing ``manifest.json``,
            ``index.faiss``, and ``rows.json``.
        expected_input_manifest: Expected ``inputs`` and ``input_fingerprint``
            used to reject a stale bundle. The fingerprint must be the SHA-256
            hash of the canonical UTF-8 JSON encoding of the inputs.

    Returns:
        The FAISS IndexFlatIP and its row-aligned metadata dictionaries.
        The index contains finite, unit-length vectors with L2 norms checked
        using an absolute tolerance of 1e-5 and zero relative tolerance.

    Raises:
        ValueError: If a checked manifest field, fingerprint, file hash, row
            record, index type, dimension, row count, or vector is invalid,
            or the bundle does not match the expected input metadata.
        json.JSONDecodeError: If the manifest or rows file is not valid JSON.
        OSError: If a bundle file cannot be opened or read.
        RuntimeError: If FAISS cannot deserialize the index.
    """

    # 1. Read and validate the manifest
    # -----------------------------------------------------------------------
    with open(directory / "manifest.json", "r", encoding="utf-8") as f:
        vector_bundle_manifest = json.load(f)

    # The manifest must be a JSON object.
    if not isinstance(vector_bundle_manifest, dict):
        raise ValueError(  # noqa: TRY004
            f"Vector bundle manifest must be a JSON object; got {type(vector_bundle_manifest).__name__}"
        )

    # `schema_version == "vector-bundle.v1"`.
    schema_version = vector_bundle_manifest.get("schema_version")
    if schema_version != "vector-bundle.v1":
        # raise ValueError("Vector bundle is stale; rebuild required")
        raise ValueError(
            f"Vector bundle manifest 'schema_version' must be 'vector-bundle.v1'; got {schema_version!r}"
        )

    # `dimensions` and `row_count` must be positive integers, excluding booleans.
    dimensions = vector_bundle_manifest.get("dimensions")
    row_count = vector_bundle_manifest.get("row_count")
    for item in (dimensions, row_count):
        if isinstance(item, bool) or not isinstance(item, int) or item < 1:
            raise ValueError(
                "Vector bundle manifest 'dimensions' and 'row_count' must be positive integers, excluding booleans; "
                f"got dimensions={dimensions!r}, row_count={row_count!r}"
            )

    # The stored fingerprint must match the canonical serialization of its own `inputs`.
    input_fingerprint = vector_bundle_manifest.get("input_fingerprint")
    vector_bundle_manifest_inputs = vector_bundle_manifest.get("inputs")
    if not isinstance(vector_bundle_manifest_inputs, dict):
        raise ValueError(  # noqa: TRY004
            f"Vector bundle manifest 'inputs' must be a JSON object; got {type(vector_bundle_manifest_inputs).__name__}"
        )

    canonical_bundle_manifest_inputs = json.dumps(
        vector_bundle_manifest_inputs,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    canonical_bundle_manifest_inputs_sha256 = hashlib.sha256(
        canonical_bundle_manifest_inputs
    ).hexdigest()
    if canonical_bundle_manifest_inputs_sha256 != input_fingerprint:
        raise ValueError(
            "Vector bundle manifest 'input_fingerprint' does not match the SHA-256 of its own canonical 'inputs'; "
            f"stored={input_fingerprint!r}, calculated={canonical_bundle_manifest_inputs_sha256!r}"
        )

    # Its `inputs` and fingerprint must match `expected_input_manifest`.
    expected_input_manifest_sha256 = expected_input_manifest.get("input_fingerprint")
    expected_input_manifest_inputs = expected_input_manifest.get("inputs")
    if (
        canonical_bundle_manifest_inputs_sha256 != expected_input_manifest_sha256
        or vector_bundle_manifest_inputs != expected_input_manifest_inputs
    ):
        raise ValueError(
            "Vector bundle is stale; rebuild required. Manifest does not match expected_input_manifest: "
            f"inputs_match={vector_bundle_manifest_inputs == expected_input_manifest_inputs}, "
            f"fingerprint_match={canonical_bundle_manifest_inputs_sha256 == expected_input_manifest_sha256}; "
            f"stored_fingerprint={input_fingerprint!r}, expected_fingerprint={expected_input_manifest_sha256!r}"
        )

    # 2. Check the files before loading FAISS
    # -----------------------------------------------------------------------
    vector_bundle_manifest_outputs = vector_bundle_manifest.get("outputs")
    if not isinstance(vector_bundle_manifest_outputs, dict):
        raise ValueError(  # noqa: TRY004
            f"Vector bundle manifest 'outputs' must be a JSON object; got {type(vector_bundle_manifest_outputs).__name__}"
        )

    # index.faiss
    manifest_index_faiss = vector_bundle_manifest_outputs.get("index")
    if not isinstance(manifest_index_faiss, dict):
        raise ValueError(  # noqa: TRY004
            f"Vector bundle manifest 'outputs.index' must be a JSON object; got {type(manifest_index_faiss).__name__}"
        )

    manifest_index_faiss_filename = manifest_index_faiss.get("file")
    manifest_index_faiss_sha256 = manifest_index_faiss.get("sha256")
    for item in (manifest_index_faiss_filename, manifest_index_faiss_sha256):
        if not isinstance(item, str) or item.strip() == "":
            raise ValueError(
                "Vector bundle manifest 'outputs.index.file' and 'outputs.index.sha256' must be non-empty strings; "
                f"got file={manifest_index_faiss_filename!r}, sha256={manifest_index_faiss_sha256!r}"
            )
    if manifest_index_faiss_filename != "index.faiss":
        raise ValueError(
            f"Vector bundle manifest 'outputs.index.file' must be 'index.faiss'; got {manifest_index_faiss_filename!r}"
        )

    with open(directory / manifest_index_faiss_filename, "rb") as f:
        file_index_faiss_sha256 = hashlib.sha256(f.read()).hexdigest()
    if manifest_index_faiss_sha256 != file_index_faiss_sha256:
        raise ValueError(
            "Vector bundle file 'index.faiss' SHA-256 does not match manifest 'outputs.index.sha256'; "
            f"declared={manifest_index_faiss_sha256!r}, calculated={file_index_faiss_sha256!r}"
        )

    # rows.json: retrieval_units_with_source_metadata
    manifest_rows_json = vector_bundle_manifest_outputs.get("rows")
    if not isinstance(manifest_rows_json, dict):
        raise ValueError(  # noqa: TRY004
            f"Vector bundle manifest 'outputs.rows' must be a JSON object; got {type(manifest_rows_json).__name__}"
        )

    manifest_rows_json_filename = manifest_rows_json.get("file")
    manifest_rows_json_sha256 = manifest_rows_json.get("sha256")
    for item in (manifest_rows_json_filename, manifest_rows_json_sha256):
        if not isinstance(item, str) or item.strip() == "":
            raise ValueError(
                "Vector bundle manifest 'outputs.rows.file' and 'outputs.rows.sha256' must be non-empty strings; "
                f"got file={manifest_rows_json_filename!r}, sha256={manifest_rows_json_sha256!r}"
            )
    if manifest_rows_json_filename != "rows.json":
        raise ValueError(
            f"Vector bundle manifest 'outputs.rows.file' must be 'rows.json'; got {manifest_rows_json_filename!r}"
        )

    with open(directory / manifest_rows_json_filename, "rb") as f:
        file_rows_json_sha256 = hashlib.sha256(f.read()).hexdigest()
    if manifest_rows_json_sha256 != file_rows_json_sha256:
        raise ValueError(
            "Vector bundle file 'rows.json' SHA-256 does not match manifest 'outputs.rows.sha256'; "
            f"declared={manifest_rows_json_sha256!r}, calculated={file_rows_json_sha256!r}"
        )

    # 3. Validate the metadata
    # -----------------------------------------------------------------------
    with open(directory / manifest_rows_json_filename, "r", encoding="utf-8") as f:
        rows_json = json.load(f)

    # rows_json:
    # It must be a list with exactly `row_count` elements.
    row_count = vector_bundle_manifest.get("row_count")
    if not isinstance(rows_json, list) or len(rows_json) != row_count:
        raise ValueError(
            f"rows.json must be a list with exactly {row_count} elements; "
            f"got {len(rows_json) if isinstance(rows_json, list) else type(rows_json).__name__}"
        )

    retrieval_ids = set()
    for i, row in enumerate(rows_json):
        # Each element must be a dictionary.
        if not isinstance(row, dict):
            raise ValueError(  # noqa: TRY004
                "each row in rows.json must be a dictionary"
            )

        # Its `row` positions must be non-boolean integers, consecutive from zero.
        position = row.get("row")
        if isinstance(position, bool) or not isinstance(position, int) or position != i:
            raise ValueError(
                f"row at position {i} in rows.json has invalid 'row' value: {position!r}; "
                f"expected non-boolean integer equal to its position ({i})"
            )

        # The `retrieval_id` values must be non-empty, unique strings.
        retrieval_id = row.get("retrieval_id")
        if (
            not isinstance(retrieval_id, str)
            or retrieval_id.strip() == ""
            or retrieval_id in retrieval_ids
        ):
            raise ValueError(
                f"row at position {i} in rows.json has invalid 'retrieval_id' value: {retrieval_id!r}; "
                "expected non-empty string unique across rows.json"
            )
        retrieval_ids.add(retrieval_id)

        # Each record must have a `source` dictionary whose `unit_id` matches its `source_unit_id`.
        source_unit_id = row.get("source_unit_id")
        source = row.get("source")
        if not isinstance(source, dict):
            raise ValueError("Row source must be a JSON object")  # noqa: TRY004

        unit_id_in_source = source.get("unit_id")
        if (
            not isinstance(source_unit_id, str)
            or not source_unit_id.strip()
            or unit_id_in_source != source_unit_id
        ):
            raise ValueError("Row source identifiers are missing or inconsistent")

    # 4. Load and validate the index
    # -----------------------------------------------------------------------
    index = faiss.read_index(str(directory / "index.faiss"))

    # Validate that it is a `faiss.IndexFlatIP` with the `faiss.METRIC_INNER_PRODUCT` metric.
    if (
        not isinstance(index, faiss.IndexFlatIP)
        or index.metric_type != faiss.METRIC_INNER_PRODUCT
    ):
        raise ValueError("Index must be an exact inner-product IndexFlatIP")

    # Validate that `index.ntotal == row_count`.
    if index.ntotal != row_count:
        raise ValueError(
            f"Vector bundle index 'ntotal' must match manifest 'row_count'; "
            f"got index.ntotal={index.ntotal}, row_count={row_count}"
        )

    # Validate that `index.d` matches `dimensions` and the embedding dimensions declared in `inputs`.
    vector_bundle_manifest_inputs_embedding = vector_bundle_manifest_inputs.get(
        "embedding"
    )
    if not isinstance(vector_bundle_manifest_inputs_embedding, dict):
        raise ValueError("Input embedding must be a JSON object")  # noqa: TRY004

    vector_bundle_manifest_inputs_embedding_dimensions = (
        vector_bundle_manifest_inputs_embedding.get("dimensions")
    )
    if (
        index.d != dimensions
        or index.d != vector_bundle_manifest_inputs_embedding_dimensions
    ):
        raise ValueError(
            "Vector bundle index 'd' must match manifest 'dimensions' and the embedding dimensions declared in 'inputs'; "
            f"got index.d={index.d}, manifest dimensions={dimensions}, "
            f"inputs.embedding dimensions={vector_bundle_manifest_inputs_embedding_dimensions}"
        )

    # Check the stored vectors
    vectors = index.reconstruct_n(0, index.ntotal)

    # all vectors must be finite
    if not np.isfinite(vectors).all():
        raise ValueError(
            "Vector bundle index vectors must all be finite; "
            f"found non-finite values at rows "
            f"{np.flatnonzero(~np.isfinite(vectors).all(axis=1)).tolist()}"
        )

    # Each vector must have an L2 norm approximately equal to one (atol=1e-5, rtol=0).
    norms = np.linalg.norm(vectors, axis=1)

    if not np.allclose(norms, 1.0, atol=1e-5, rtol=0):
        raise ValueError(
            "Vector bundle index vectors must all have an L2 norm equal to one "
            "(atol=1e-5, rtol=0); found non-unit norms at rows "
            f"{np.flatnonzero(~np.isclose(norms, 1.0, atol=1e-5, rtol=0)).tolist()}"
        )

    return index, rows_json
