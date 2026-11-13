"""Prepare the frozen development questions and inspect query embedding cache state."""

from collections import Counter
from copy import deepcopy
from pathlib import Path

from knowledge_copilot.retrieval.embeddings import (
    embedding_cache_key,
    load_cached_embedding,
)
from knowledge_copilot.utils.validations import (
    validate_int_notboolean,
    validate_nonempty_string,
)


def _extract_question_ids(questions, *, split: str) -> list[str]:
    """Return the identifiers of the questions of one split.

    Args:
        questions: The questions of the split, in their frozen order.
        split: The name of the split, used in the error messages.

    Returns:
        The identifiers of the questions, in the order in which the
        questions appear.

    Raises:
        ValueError: If the split is not a list, if a question is not a
            mapping, or if its ``id`` is missing or is not a non-empty
            string.
    """

    if not isinstance(questions, list):
        raise ValueError(  # noqa: TRY004
            f"Invalid golden_set['{split}'] value: expected a list of question "
            f"dictionaries, got {questions!r}."
        )

    question_ids = []

    for index, question in enumerate(questions):
        if not isinstance(question, dict):
            raise ValueError(  # noqa: TRY004
                f"Invalid question at position {index} of the '{split}' split: "
                f"expected a mapping, got {question!r}."
            )

        question_id = question.get("id")
        validate_nonempty_string(
            question_id,
            f"Invalid question 'id' value at position {index} of the '{split}' "
            f"split: expected a non-empty string, got {question_id!r}.",
        )

        question_ids.append(question_id)

    return question_ids


def _describe_mismatch(expected: list[str], actual: list[str]) -> str:
    """Describe how the found identifiers differ from the expected ones.

    Args:
        expected: The identifiers the split must contain, in order.
        actual: The identifiers found in the split, in order.

    Returns:
        A short summary naming the missing, the unexpected and the
        duplicated identifiers, or the difference in their order.
    """

    expected_set = set(expected)
    actual_set = set(actual)

    missing = [item for item in expected if item not in actual_set]
    unexpected = [item for item in actual if item not in expected_set]
    duplicated = [item for item, count in Counter(actual).items() if count > 1]

    parts = []

    if missing:
        parts.append(f"missing {missing}")
    if unexpected:
        parts.append(f"unexpected {unexpected}")
    if duplicated:
        parts.append(f"duplicated {duplicated}")
    if not parts and list(expected) != list(actual):
        parts.append("the identifiers are out of order")
    if not parts:
        parts.append(f"expected {len(expected)} ids, got {len(actual)}")

    return "; ".join(parts)


def _load_query_vector(
    cache_dir: Path,
    cache_key: str,
    dimensions: int,
    *,
    question_id: str,
) -> list[float] | None:
    """Load one cached query vector, reporting a corrupt entry as an error.

    A cache file that does not exist is a cache miss and returns None. A
    cache file that exists but holds invalid contents is a data error, not a
    miss: it is reported as a ValueError naming the question and the
    offending file, so a corrupted cache is never silently treated as an
    absent vector.

    Args:
        cache_dir: Directory holding the cached embedding files.
        cache_key: Cache identifier of the query embedding.
        dimensions: Required number of values in the embedding.
        question_id: Identifier of the question the vector belongs to.

    Returns:
        The cached embedding, or None when the cache has no entry for it.

    Raises:
        ValueError: If the cache entry exists but its contents are invalid.
            The original error is kept as the cause of the new one.
    """
    try:
        return load_cached_embedding(cache_dir, cache_key, dimensions)
    except ValueError as error:
        raise ValueError(
            f"Corrupted embedding cache entry for question {question_id!r} at "
            f"{cache_dir / f'{cache_key}.json'}: {error}"
        ) from error


def prepare_development_inputs(
    golden_set: dict,
    freeze_manifest: dict,
    *,
    embedding_model: str,
    dimensions: int,
    cache_dir: Path,
) -> dict:
    """Return the validated development questions and their query cache state.

    Validate the frozen golden set against its freeze manifest, keep only the
    thirty development questions in their frozen order, and report which of
    their query embeddings are already present in the local cache.

    The manifest must declare the ``golden-set-freeze.v1`` schema and a
    dataset version matching ``golden_set["version"]``. The development split
    must contain exactly ``seed-001``…``seed-020`` followed by
    ``dev-001``…``dev-010``, and the reserved split exactly
    ``reserved-001``…``reserved-020``.

    Every question gets a deterministic cache key derived from its exact text,
    the embedding model and the requested dimensions. A missing cache file is
    reported as a cache miss, while a corrupted cache entry is raised as an
    error instead of being counted as an absent vector.

    Args:
        golden_set: The assembled golden set holding the ``version``,
            ``development`` and ``reserved`` splits.
        freeze_manifest: The freeze manifest produced by the golden set
            audit, carrying the ``schema_version``, the ``audit`` section and
            the fingerprint of the frozen dataset.
        embedding_model: Name of the embedding model used for the query
            vectors.
        dimensions: Number of dimensions requested for the query vectors.
            Must be an integer between 1 and 1536.
        cache_dir: Directory holding the cached embedding files.

    Returns:
        A new dictionary with the ``split``, the
        ``golden_set_fingerprint``, the ``question_count``, the deep-copied
        ``questions``, the ``embedding`` configuration, the
        ``query_embedding_cache_keys``, the ``query_vectors`` found in the
        cache, the ``cached_question_count`` and the
        ``missing_question_ids``.

    Raises:
        ValueError: If the manifest schema or dataset version does not match,
            if either split does not have the expected composition, if
            ``dimensions`` is not an integer between 1 and 1536, or if a
            cached query embedding exists but holds invalid contents.
    """

    # 1. Validate that `freeze_manifest["schema_version"]` is `golden-set-freeze.v1`.
    if freeze_manifest.get("schema_version") != "golden-set-freeze.v1":
        raise ValueError(
            "freeze_manifest['schema_version'] must be 'golden-set-freeze.v1', "
            f"got {freeze_manifest.get('schema_version')!r}"
        )

    # 2. Check that the manifest version matches `golden_set["version"]`.
    manifest_version = freeze_manifest.get("audit", {}).get("dataset_version")
    golden_set_version = golden_set.get("version")
    if manifest_version != golden_set_version:
        raise ValueError(
            "freeze_manifest['audit']['dataset_version'] must match "
            f"golden_set['version'], got {manifest_version!r} != {golden_set_version!r}"
        )

    # 3. Validate the exact composition:
    #       - `development`: `seed-001`…`seed-020`, followed by `dev-001`…`dev-010`.
    #       - `reserved`: `reserved-001`…`reserved-020`.
    development = golden_set.get("development")
    reserved = golden_set.get("reserved")

    expected_development_ids = [f"seed-{i:03d}" for i in range(1, 21)] + [
        f"dev-{i:03d}" for i in range(1, 11)
    ]
    expected_reserved_ids = [f"reserved-{i:03d}" for i in range(1, 21)]

    development_ids = _extract_question_ids(development, split="development")
    reserved_ids = _extract_question_ids(reserved, split="reserved")

    if development_ids != expected_development_ids:
        raise ValueError(
            "golden_set['development'] must contain exactly 'seed-001'…'seed-020' "
            "followed by 'dev-001'…'dev-010', got "
            f"{_describe_mismatch(expected_development_ids, development_ids)}"
        )

    if reserved_ids != expected_reserved_ids:
        raise ValueError(
            "golden_set['reserved'] must contain exactly 'reserved-001'…'reserved-020', "
            f"got {_describe_mismatch(expected_reserved_ids, reserved_ids)}"
        )

    # 4. Validate `dimensions`:
    #   - It must be an `int`, but not a `bool`.
    #   - Allowed range: 1–1536.
    validate_int_notboolean(dimensions)
    if not 1 <= dimensions <= 1536:
        raise ValueError(
            f"Invalid 'dimensions' value: expected an integer between 1 and 1536, "
            f"got {dimensions!r}."
        )

    # 5. Work only with the 30 questions of `development`.
    # Deep-copy those questions so no mutable state is shared with the input.
    query_vectors = {}
    missing_question_ids = []
    query_embedding_cache_keys = {}
    cached_question_count = 0
    development_questions = deepcopy(development)

    for question in development_questions:
        id = question.get("id")

        # Compute its key with `embedding_cache_key(...)`.
        embedding_key = embedding_cache_key(
            model=embedding_model, text=question.get("question"), dimensions=dimensions
        )
        query_embedding_cache_keys[id] = embedding_key

        # Try to load the vector with `load_cached_embedding(...)`.
        # A corrupted cache entry is not a plain cache miss: the error
        # propagates instead of being counted as an absent vector.
        embedding = _load_query_vector(
            cache_dir, embedding_key, dimensions, question_id=id
        )

        # Store the vector when it exists.
        if embedding is not None:
            query_vectors[id] = embedding
            cached_question_count += 1
        else:
            missing_question_ids.append(id)

    return {
        "split": "development",
        "golden_set_fingerprint": freeze_manifest["audit"]["fingerprint"],
        "question_count": len(development),
        "questions": development_questions,
        "embedding": {
            "model": embedding_model,
            "dimensions": dimensions,
        },
        "query_embedding_cache_keys": query_embedding_cache_keys,
        "query_vectors": query_vectors,
        "cached_question_count": cached_question_count,
        "missing_question_ids": missing_question_ids,
    }
