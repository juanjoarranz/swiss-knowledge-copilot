"""Prepare the frozen reserved questions for the declared one-shot plan."""

from copy import deepcopy
from pathlib import Path

from knowledge_copilot.retrieval.embeddings import (
    embedding_cache_key,
    load_cached_embedding,
)
from knowledge_copilot.utils.fingerprint import canonical_sha256


def prepare_reserved_inputs(
    golden_set: dict,
    freeze_manifest: dict,
    plan: dict,
    *,
    embedding_model: str,
    dimensions: int,
    cache_dir: Path,
) -> dict:
    """Prepare reserved questions and cached query vectors for retrieval.

    Before accessing reserved inputs, verify the plan's canonical fingerprint,
    require ``plan_status="declared-before-reserved"``, and require
    ``guardrails.reserved_opened`` to be exactly the boolean ``False``.
    Also require the freeze manifest to declare
    ``schema_version="golden-set-freeze.v1"`` and to carry an
    ``audit.dataset_version`` matching the Golden Set ``version``.
    Deep-copy ``golden_set["reserved"]`` and require exactly the IDs
    ``reserved-001`` through ``reserved-020`` in order, with 13 English and
    7 French questions. Development question IDs are not accepted. Build each
    cache key from the embedding model, exact question text, and dimensions,
    then read its vector from the local cache. Missing files are recorded
    without generating embeddings or calling a provider.

    Args:
        golden_set: Golden Set containing reserved question records with
            ``id`` and ``question`` fields, including any nested annotations,
            and ``language`` values of ``en`` or ``fr``, plus the dataset
            ``version`` used for the freeze comparison.
        freeze_manifest: Freeze metadata containing
            ``schema_version="golden-set-freeze.v1"``, an
            ``audit.dataset_version`` matching the Golden Set version, and
            ``audit.fingerprint``.
        plan: Declared reserved retrieval plan containing ``plan_fingerprint``
            and ``plan_status="declared-before-reserved"``, with
            ``guardrails.reserved_opened`` set to the boolean ``False``.
        embedding_model: Embedding model name used to identify cached vectors.
        dimensions: Expected vector length, also included in each cache key.
        cache_dir: Directory containing the locally cached embedding files.

    Returns:
        A reserved-input package with deep-copied questions, plan and Golden
        Set fingerprints, embedding configuration, cache keys and available
        vectors keyed by question ID, the cached count, and missing question
        IDs in input order. ``question_count`` is fixed at 20. The returned
        ``opened-for-declared-plan`` status records access to reserved inputs,
        not execution of retrieval. Questions, including nested annotations,
        do not share mutable state with the Golden Set. None of the supplied
        Golden Set, freeze manifest, or plan is modified.

    Raises:
        KeyError: A required input field is absent.
        ValueError: The plan fingerprint, declaration status, or unopened
            guardrail is invalid; the freeze schema or dataset version does
            not match; the reserved IDs or language composition is invalid;
            or an existing cache file has invalid JSON, a mismatched key,
            invalid numeric values, or an unexpected vector length. Cache
            validation errors propagate rather than becoming cache misses.
        UnicodeDecodeError: A cache file cannot be decoded as UTF-8.
        OSError: Reading a cache file fails.

    Notes:
        The Golden Set content fingerprint and other plan fields are not
        validated here. A complete cache is not required: missing files are
        reported in input order while available vectors are still loaded.
        This function performs no retrieval or evaluation.
    """
    declared_fingerprint = plan["plan_fingerprint"]
    fingerprint_payload = {
        key: deepcopy(value) for key, value in plan.items() if key != "plan_fingerprint"
    }
    computed_fingerprint = canonical_sha256(fingerprint_payload)

    if computed_fingerprint != declared_fingerprint:
        raise ValueError("Plan fingerprint does not match the declared plan content.")

    if plan.get("plan_status") != "declared-before-reserved":
        raise ValueError(
            "Reserved inputs require a plan with status " "'declared-before-reserved'."
        )

    # The second ``{}`` is the default value for a missing "guardrails" key:
    # an empty mapping, so the nested lookup returns ``None`` (not a
    # KeyError) when the plan declares no guardrails.
    if plan.get("guardrails", {}).get("reserved_opened") is not False:
        raise ValueError(
            "Reserved inputs require guardrails.reserved_opened to be False."
        )

    if freeze_manifest["schema_version"] != "golden-set-freeze.v1":
        raise ValueError(
            "freeze_manifest['schema_version'] must be 'golden-set-freeze.v1', "
            f"got {freeze_manifest.get('schema_version')!r}"
        )

    if freeze_manifest["audit"]["dataset_version"] != golden_set["version"]:
        raise ValueError(
            "freeze_manifest dataset_version must match the Golden Set version, "
            f"got {freeze_manifest['audit']['dataset_version']!r} and "
            f"{golden_set['version']!r}."
        )

    reserved_questions = deepcopy(golden_set["reserved"])
    expected_question_ids = [f"reserved-{index:03d}" for index in range(1, 21)]
    if [question.get("id") for question in reserved_questions] != expected_question_ids:
        raise ValueError(
            "The reserved split must contain reserved-001 through reserved-020 "
            "exactly once and in order."
        )

    languages = [question.get("language") for question in reserved_questions]
    if languages.count("en") != 13 or languages.count("fr") != 7:
        raise ValueError(
            "The reserved language composition must be 13 English and 7 French questions."
        )

    query_embedding_cache_keys = {}
    query_vectors = {}
    missing_question_ids = []

    for question in reserved_questions:
        question_id = question["id"]
        key = embedding_cache_key(embedding_model, question["question"], dimensions)
        query_embedding_cache_keys[question_id] = key
        vector = load_cached_embedding(cache_dir, key, dimensions)
        if vector is None:
            missing_question_ids.append(question_id)
        else:
            query_vectors[question_id] = vector

    return {
        "split": "reserved",
        "reserved_status": "opened-for-declared-plan",
        "plan_fingerprint": plan["plan_fingerprint"],
        "golden_set_fingerprint": freeze_manifest["audit"]["fingerprint"],
        "question_count": 20,
        "questions": reserved_questions,
        "embedding": {
            "model": embedding_model,
            "dimensions": dimensions,
        },
        "query_embedding_cache_keys": query_embedding_cache_keys,
        "query_vectors": query_vectors,
        "cached_question_count": len(query_vectors),
        "missing_question_ids": missing_question_ids,
    }
