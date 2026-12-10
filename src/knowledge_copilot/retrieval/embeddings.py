import hashlib
import json
import math
import os
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import tiktoken
from dotenv import load_dotenv
from openai import OpenAI
from openai.types import CreateEmbeddingResponse

from knowledge_copilot.retrieval.api_usage import (
    EMBEDDING_MODEL,
    EMBEDDING_USD_PER_MILLION,
    PRICE_CHECKED_ON,
    PRICE_SOURCE,
    append_usage_record,
    embedding_cost_usd,
    ensure_budget,
    mark_usage_call_started,
    read_budget_total_usd,
)

EMBEDDING_MAX_INPUT_TOKENS = 8192


def embedding_cache_key(model: str, text: str, dimensions: int | None = None) -> str:
    """Build a deterministic cache key for an embedding request.

    Hash a canonical JSON payload containing the model name, the requested
    dimensions, and the SHA-256 digest of the text. The text itself is not
    stored in the key, only its digest, so the key does not leak the input
    content. Sorting the payload keys and using compact separators makes the
    key stable regardless of argument ordering or whitespace.

    Args:
        model: Name of the embedding model used for the request.
        text: The input text to embed.
        dimensions: Number of dimensions requested, or None when the model
            default applies.

    Returns:
        A hexadecimal SHA-256 digest uniquely identifying the request.
    """

    payload = {
        "model": model,
        "dimensions": dimensions,
        "text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    }

    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))

    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def save_cached_embedding(cache_dir: Path, key: str, embedding: list[float]) -> None:
    """Validate and store an embedding in a local JSON cache.

    Create the cache directory if needed and write a JSON object containing
    ``key`` and ``embedding`` to ``<key>.json``. Write through a temporary
    ``<key>.json.tmp`` file, then replace any existing destination with
    ``os.replace`` to avoid exposing a partially written destination file.

    Args:
        cache_dir: Directory in which to store the cache file.
        key: Cache identifier used as the filename stem and stored in the
            payload. Typically produced by ``embedding_cache_key``.
        embedding: Non-empty list of finite integers or floats. Booleans
            are not accepted.

    Returns:
        None.

    Raises:
        ValueError: If the embedding is not a non-empty list of finite
            numbers, or contains a boolean.
        OSError: If directory creation, writing, or replacement fails.
    """
    if (
        not isinstance(embedding, list)
        or not embedding
        or any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            for value in embedding
        )
    ):
        raise ValueError("Embedding must be a non-empty list of finite numbers")

    cache_dir.mkdir(parents=True, exist_ok=True)
    path = cache_dir / f"{key}.json"
    temporary = path.with_name(path.name + ".tmp")
    payload = {"key": key, "embedding": embedding}
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )
    temporary.write_bytes(serialized)

    try:
        os.replace(temporary, path)
    except OSError:
        temporary.unlink(missing_ok=True)
        raise


def load_cached_embedding(
    cache_dir: Path, key: str, expected_dimensions: int
) -> list[float] | None:
    """Load a cached embedding and validate its key, values, and dimensions.

    Read ``<key>.json`` from the cache directory. A missing file is a cache
    miss; an existing file with invalid contents raises an error rather
    than being treated as a cache miss. Numeric values are returned as
    decoded from JSON, without conversion or normalization.

    Args:
        cache_dir: Directory containing cached embedding files.
        key: Cache identifier used to locate the file and verify the
            payload's stored key.
        expected_dimensions: Required number of values in the embedding.

    Returns:
        The validated embedding, or None if the cache file does not exist.

    Raises:
        ValueError: If the payload is not a JSON object, its key does not
            match, the embedding is not a non-empty list of finite numbers
            excluding booleans, or its length differs from the expected
            dimensions.
        json.JSONDecodeError: If the file contains malformed JSON. This
            exception is a subclass of ValueError.
        UnicodeDecodeError: If the file cannot be decoded as UTF-8.
        OSError: If accessing or reading the file fails.
    """

    path = cache_dir / f"{key}.json"
    if not path.exists():
        return None

    cached_embedding = json.loads(path.read_text(encoding="utf-8"))

    if not isinstance(cached_embedding, dict):
        # Invalid cache contents are data errors, not caller type errors.
        raise ValueError("Cached embedding must be a JSON object")  # noqa: TRY004

    if cached_embedding.get("key") != key:
        raise ValueError("Cached embedding key does not match")

    embedding = cached_embedding.get("embedding")
    if (
        not isinstance(embedding, list)
        or not embedding
        or any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            for value in embedding
        )
    ):
        raise ValueError("Cached embedding must be a non-empty list of finite numbers")

    if len(embedding) != expected_dimensions:
        raise ValueError("Cached embedding has unexpected dimensions")

    return embedding


def embedding_batches(
    texts: list[str],
    max_items: int = 64,
    max_tokens: int = 20000,
    max_input_tokens: int = 8000,
) -> list[list[str]]:
    """Group texts into batches bounded by item count and token count.

    Preserve input order and count tokens using the tokenizer for
    ``text-embedding-3-small``. Keep each text intact; reject texts that
    exceed the per-input limit or cannot fit within a batch's token budget.

    Args:
        texts: List of non-empty strings to batch.
        max_items: Maximum number of texts per batch, from 1 to 2048.
            Defaults to 64.
        max_tokens: Maximum total tokens per batch, from 1 to 300,000.
            Defaults to 20,000.
        max_input_tokens: Maximum tokens per text, from 1 to 8192.
            Defaults to 8000.

    Returns:
        A list of non-empty batches in input order. An empty input list
        produces an empty list.

    Raises:
        ValueError: If texts is None, a limit is outside its allowed range,
            a text is empty, or a text exceeds the per-input or batch token
            limit.
    """

    encoding = tiktoken.encoding_for_model("text-embedding-3-small")

    if texts is None:
        raise ValueError("A list of strings is required")

    if not (1 <= max_items <= 2048):
        raise ValueError("Maximum number of items not within the limits")

    if not (1 <= max_tokens <= 300_000):
        raise ValueError("Maximum number of tokens not within the limits")

    if not (1 <= max_input_tokens <= EMBEDDING_MAX_INPUT_TOKENS):
        raise ValueError("Maximum number of input tokens not within the limits")

    batches: list[list[str]] = []
    batch: list[str] = []
    count_tokens = 0
    for index, text in enumerate(texts):
        if text == "":
            raise ValueError("Invalid empty string")

        text_tokens = len(encoding.encode_ordinary(text))
        if text_tokens > max_input_tokens:
            raise ValueError(f"Exceeded maximum input token limit: {max_input_tokens}")

        if text_tokens > max_tokens:
            raise ValueError("Input cannot fit in a batch")

        count_tokens += text_tokens

        if len(batch) >= max_items or count_tokens > max_tokens:
            if len(batch) > 0:
                batches.append(batch)
            batch = []
            count_tokens = text_tokens

        if count_tokens <= max_tokens and len(batch) < max_items:
            batch.append(text)

        if index + 1 == len(texts):
            batches.append(batch)

    return batches


def ordered_embeddings(
    response: CreateEmbeddingResponse,
    expected_count: int,
    expected_dimensions: int,
) -> list[list[float]]:
    """Validate an embedding response and return embeddings in index order.

    Sort the response's data items by their ``index`` field, then verify
    that the indices form a contiguous, non-duplicated sequence starting
    at zero. Each embedding must have exactly ``expected_dimensions``
    values, and every value must be a finite integer or float (booleans
    are rejected).

    Args:
        response: The embedding response returned by the API.
        expected_count: Required number of embeddings in the response.
        expected_dimensions: Required number of values in each embedding.

    Returns:
        A list of embeddings ordered by their ``index`` field.

    Raises:
        ValueError: If the response contains a different number of
            embeddings than ``expected_count``, if ``expected_count`` or
            ``expected_dimensions`` is not positive, if the indices are
            not a contiguous sequence starting at zero, if an embedding
            has the wrong number of dimensions, or if any value is a
            boolean, not a number, or not finite.
    """

    if len(response.data) != expected_count:
        raise ValueError(
            f"Expected {expected_count} embeddings, but got {len(response.data)}"
        )

    if expected_count <= 0 or expected_dimensions <= 0:
        raise ValueError("Expected count and dimensions must be positive")

    sorted_data = sorted(response.data, key=lambda item: item.index)
    embeddings = []
    for index, item in enumerate(sorted_data):
        # validate sequencial and not duplicated embedding index
        if index != item.index:
            raise ValueError("Invalid embedding index")

        if len(item.embedding) != expected_dimensions:
            raise ValueError(
                f"Expected embedding dimension {expected_dimensions}, but got {len(item.embedding)}"
            )

        for value in item.embedding:
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError("Not valid embedding dimension value type")

        embeddings.append(item.embedding)

    return embeddings


def create_embedding_client(env_path: Path | None = None) -> OpenAI:
    """Create an OpenAI client using optional dotenv configuration."""
    if env_path is not None:
        if not env_path.is_file():
            raise FileNotFoundError(f"Environment file does not exist: {env_path}")

        load_dotenv(env_path, override=False, encoding="utf-8-sig")

    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is missing or empty")

    return OpenAI(
        api_key=api_key,
        max_retries=0,
        timeout=30.0,
    )


def request_embedding_batch(
    client: OpenAI,
    texts: list[str],
    usage_path: Path,
    dimensions: int = 1536,
) -> list[list[float]]:
    """Request one embedding batch with budget checks and usage accounting.

    Validate the inputs and check the recorded spending against a conservative
    cost estimate based on 8192 tokens per text before sending the request.
    Record that estimate if the request fails or the reported token count is
    invalid. For a matching response model and valid token count, record the
    provider-token cost before validating and ordering the vectors.

    Args:
        client: OpenAI client with automatic retries disabled (max_retries=0).
        texts: Non-empty list of texts that fit into exactly one batch under
            the default limits of ``embedding_batches``.
        usage_path: Path to the persistent JSONL usage ledger.
        dimensions: Number of values requested per embedding, from 1 to 1536.
            Defaults to 1536. Booleans and non-integers are rejected.

    Returns:
        Validated embeddings in input order, with one vector per text.

    Raises:
        ValueError: If the inputs, retry configuration, usage ledger, response
            model, token count, or embedding vectors are invalid.
        RuntimeError: If projected spending exceeds the development budget.
        OSError: If reading or writing the usage ledger fails.

    Exceptions from the API request are re-raised after recording the
    conservative cost, provided that writing the usage record succeeds.
    """

    # Reject an empty batch.
    if not texts:
        raise ValueError("The text batch must not be empty")

    # Reject boolean, non-integer, or out-of-range dimensions.
    if (
        isinstance(dimensions, bool)
        or not isinstance(dimensions, int)
        or not 1 <= dimensions <= 1536
    ):
        raise ValueError("Invalid dimensions")

    # Validate the texts and require exactly one embedding batch.
    batches = embedding_batches(texts)
    if len(batches) != 1:
        raise ValueError("Texts must fit into exactly one embedding batch")

    # Disable automatic retries so that only one request is accounted for.
    if client.max_retries != 0:
        raise ValueError("Client max_retries must be 0 to prevent automatic retries")

    # Read the accumulated usage cost.
    total_usage_usd = read_budget_total_usd(usage_path)

    # Check the budget using the model's maximum of 8192 tokens per input.
    upper_bound_usd = embedding_cost_usd(EMBEDDING_MAX_INPUT_TOKENS * len(texts))
    ensure_budget(
        spent_usd=total_usage_usd,
        estimated_usd=upper_bound_usd,
    )

    usage_record = {
        "schema_version": "api-usage.v1",
        "call_id": str(uuid4()),
        "operation": "embedding",
        "model": EMBEDDING_MODEL,
        "requested_at": datetime.now(UTC).isoformat(),
        "input_count": len(texts),
        "dimensions": dimensions,
        "upper_bound_input_tokens": EMBEDDING_MAX_INPUT_TOKENS * len(texts),
        "prompt_tokens": None,
        "total_tokens": None,
        "usd_per_million_tokens": str(EMBEDDING_USD_PER_MILLION),
        "price_checked_on": PRICE_CHECKED_ON,
        "price_source": PRICE_SOURCE,
        "cost_usd": str(upper_bound_usd),
        "cost_basis": "upper_bound",
    }

    # Request the embeddings.
    try:
        # Record that a provider API call has started
        mark_usage_call_started()

        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=texts,
            dimensions=dimensions,
            encoding_format="float",
        )
    except Exception:
        # Record the conservative cost and re-raise the request exception.
        # A connection failure must not be treated as zero consumption.
        append_usage_record(
            path=usage_path,
            record=usage_record,
        )
        raise

    # Validate the response before using provider tokens for accounting.
    # Require the requested model and a non-negative integer token count,
    # excluding booleans.
    if response.model != EMBEDDING_MODEL:
        append_usage_record(
            path=usage_path,
            record=usage_record,
        )
        raise ValueError("Unexpected embedding response model")

    if (
        isinstance(response.usage.prompt_tokens, bool)
        or not isinstance(response.usage.prompt_tokens, int)
        or not 0 <= response.usage.prompt_tokens
    ):
        append_usage_record(
            path=usage_path,
            record=usage_record,
        )
        raise ValueError("Invalid prompt tokens response")

    if (
        isinstance(response.usage.total_tokens, bool)
        or not isinstance(response.usage.total_tokens, int)
        or not response.usage.prompt_tokens <= response.usage.total_tokens
    ):
        append_usage_record(
            path=usage_path,
            record=usage_record,
        )
        raise ValueError("Invalid prompt total tokens response")

    # Record the provider-token cost before validating the vectors.
    append_usage_record(
        path=usage_path,
        record={
            **usage_record,
            "prompt_tokens": response.usage.prompt_tokens,
            "total_tokens": response.usage.total_tokens,
            "cost_usd": str(embedding_cost_usd(response.usage.prompt_tokens)),
            "cost_basis": "provider_tokens",
        },
    )

    # Return the validated vectors in input order.
    return ordered_embeddings(
        response=response, expected_count=len(texts), expected_dimensions=dimensions
    )


def embed_texts(
    client: OpenAI,
    texts: list[str],
    cache_dir: Path | None,
    usage_path: Path,
    dimensions: int = 1536,
) -> list[list[float]]:
    """Embed texts using a local cache and usage-accounted API requests.

    Validate all texts before making any request, then load cached vectors
    and request only missing texts, without duplicates. Save new vectors
    to the cache and return them in the original input order, including
    repeated texts. When ``cache_dir`` is None, the cache is disabled:
    no cache is read or written and every text is requested from the API.

    Args:
        client: OpenAI client with automatic retries disabled (max_retries=0).
        texts: List of non-empty texts within the default limits of
            ``embedding_batches``.
        cache_dir: Directory used to load and store cached embeddings.
            None disables the cache entirely, so no cached embedding is
            reused and no new embedding is stored.
        usage_path: Path to the persistent JSONL usage ledger.
        dimensions: Number of values per embedding, from 1 to 1536.
            Defaults to 1536. Booleans and non-integers are rejected.

    Returns:
        One embedding per input text, in input order. An empty input list
        produces an empty list without making an API request.

    Raises:
        ValueError: If dimensions, texts, cached data, request configuration,
            usage ledger, or API response are invalid.
        RuntimeError: If projected spending exceeds the development budget.
        OSError: If accessing the cache or usage ledger fails.

    Exceptions from API requests are propagated by ``request_embedding_batch``.
    """

    # Reject boolean, non-integer, or out-of-range dimensions.
    if (
        isinstance(dimensions, bool)
        or not isinstance(dimensions, int)
        or not 1 <= dimensions <= 1536
    ):
        raise ValueError("Invalid dimensions")

    # A None cache directory disables the cache: request every text and
    # store nothing on disk.

    # Validate all texts before making any request.
    batches = embedding_batches(texts=texts)
    if cache_dir is None:
        result_embeddings = []
        for batch in batches:
            vectors = request_embedding_batch(
                client=client,
                texts=batch,
                usage_path=usage_path,
                dimensions=dimensions,
            )
            result_embeddings.extend(vectors)
        return result_embeddings

    # Build cache keys for unique texts in first-occurrence order.
    cache_keys = {}
    for text in texts:
        cache_key = embedding_cache_key(EMBEDDING_MODEL, text, dimensions)
        if not cache_key in cache_keys:
            cache_keys[cache_key] = text

    # Load available vectors for each unique cache key.
    cached_embeddings = {}
    for key in cache_keys:
        embedding = load_cached_embedding(cache_dir, key, dimensions)
        if not embedding is None:
            cached_embeddings[key] = embedding

    # Collect missing texts without duplicates in first-occurrence order.
    absent_embeddings = {}
    for key, text in cache_keys.items():
        if not cached_embeddings.get(key):
            absent_embeddings[key] = text

    # Split missing texts into batches.
    absent_text_batches = embedding_batches(
        [text for text in absent_embeddings.values()]
    )

    # Request each batch and store its vectors in the cache and lookup dictionary.
    for texts_batch in absent_text_batches:
        embeddings_batch = request_embedding_batch(
            client=client,
            texts=texts_batch,
            usage_path=usage_path,
            dimensions=dimensions,
        )

        for text, embedding in zip(texts_batch, embeddings_batch):
            key = next((k for k, v in absent_embeddings.items() if v == text), None)
            save_cached_embedding(cache_dir=cache_dir, key=key, embedding=embedding)
            cached_embeddings[key] = embedding
            del absent_embeddings[key]

    # Restore the original input order, including repeated texts.
    result_embeddings = []
    for text in texts:
        # Find the cache key corresponding to the text.
        key = next((k for k, v in cache_keys.items() if v == text), None)
        result_embeddings.append(cached_embeddings[key])

    return result_embeddings
