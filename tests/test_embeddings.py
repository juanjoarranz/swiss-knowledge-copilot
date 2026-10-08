import json
from decimal import Decimal
from pathlib import Path
from unittest.mock import Mock

import pytest
from openai.types import CreateEmbeddingResponse, Embedding
from openai.types.create_embedding_response import Usage

from knowledge_copilot.retrieval.api_usage import (
    append_usage_record,
    read_budget_total_usd,
)
from knowledge_copilot.retrieval.embeddings import (
    embed_texts,
    embedding_cache_key,
    load_cached_embedding,
    request_embedding_batch,
    save_cached_embedding,
)


def test_cache_key_tracks_exact_input_and_configuration():
    key = embedding_cache_key("test-model", "hello")

    assert key == embedding_cache_key("test-model", "hello")
    assert key != embedding_cache_key("test-model", "hello ")
    assert key != embedding_cache_key("other-model", "hello")
    assert key != embedding_cache_key("test-model", "hello", 512)


def test_embedding_cache_round_trip(tmp_path: Path):
    key = embedding_cache_key("test-model", "hello")
    vector = [0.1, 0.2, 0.3]

    assert load_cached_embedding(tmp_path, key, 3) is None

    save_cached_embedding(tmp_path, key, vector)

    assert load_cached_embedding(tmp_path, key, 3) == vector
    with pytest.raises(ValueError):
        load_cached_embedding(tmp_path, key, 4)


@pytest.mark.parametrize(
    "payload",
    [
        [],
        {"key": "wrong-key", "embedding": [0.1, 0.2, 0.3]},
        {"embedding": None},
    ],
)
def test_corrupt_cache_is_an_error(tmp_path: Path, payload):
    key = embedding_cache_key("test-model", "hello")
    path = tmp_path / f"{key}.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    with pytest.raises(ValueError):
        load_cached_embedding(tmp_path, key, 3)


@pytest.mark.parametrize("vector", [[], [True], [float("nan")], [float("inf")]])
def test_invalid_embedding_is_not_saved(tmp_path: Path, vector):
    key = embedding_cache_key("test-model", "hello")

    with pytest.raises(ValueError):
        save_cached_embedding(tmp_path, key, vector)

    assert not (tmp_path / f"{key}.json").exists()


def test_exhausted_budget_prevents_provider_call(tmp_path: Path):
    ledger = tmp_path / "usage.jsonl"
    append_usage_record(
        ledger,
        {
            "schema_version": "api-usage.v1",
            "call_id": "previous-call",
            "operation": "embedding",
            "model": "text-embedding-3-small",
            "cost_usd": "30",
            "cost_basis": "provider_tokens",
        },
    )
    original = ledger.read_bytes()
    client = Mock()
    client.max_retries = 0

    with pytest.warns(UserWarning), pytest.raises(RuntimeError):
        request_embedding_batch(client, ["hello"], ledger, dimensions=3)

    client.embeddings.create.assert_not_called()
    assert ledger.read_bytes() == original


@pytest.mark.parametrize(
    ("model", "vector", "cost_basis", "expected_cost"),
    [
        (
            "unexpected-model",
            [1.0, 0.0, 0.0],
            "upper_bound",
            Decimal("0.00016384"),
        ),
        (
            "text-embedding-3-small",
            [1.0, 0.0],
            "provider_tokens",
            Decimal("0.00000002"),
        ),
    ],
)
def test_rejected_response_preserves_usage(
    tmp_path: Path,
    model: str,
    vector: list[float],
    cost_basis: str,
    expected_cost: Decimal,
):
    ledger = tmp_path / "usage.jsonl"
    client = Mock()
    client.max_retries = 0
    client.embeddings.create.return_value = CreateEmbeddingResponse(
        data=[
            Embedding(index=0, embedding=vector, object="embedding"),
        ],
        model=model,
        object="list",
        usage=Usage(prompt_tokens=1, total_tokens=1),
    )

    with pytest.raises(ValueError):
        request_embedding_batch(client, ["hello"], ledger, dimensions=3)

    client.embeddings.create.assert_called_once()
    records = [
        json.loads(line) for line in ledger.read_text(encoding="utf-8").splitlines()
    ]
    assert len(records) == 1
    assert records[0]["cost_basis"] == cost_basis
    assert read_budget_total_usd(ledger) == expected_cost


def test_cached_texts_preserve_order_without_additional_usage(tmp_path: Path):
    cache_dir = tmp_path / "cache"
    ledger = tmp_path / "usage.jsonl"
    client = Mock()
    client.max_retries = 0
    client.embeddings.create.return_value = CreateEmbeddingResponse(
        data=[
            Embedding(
                index=1,
                embedding=[0.0, 1.0, 0.0],
                object="embedding",
            ),
            Embedding(
                index=0,
                embedding=[1.0, 0.0, 0.0],
                object="embedding",
            ),
        ],
        model="text-embedding-3-small",
        object="list",
        usage=Usage(prompt_tokens=2, total_tokens=2),
    )
    texts = ["hello", "world", "hello"]
    expected = [
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [1.0, 0.0, 0.0],
    ]

    assert embed_texts(client, texts, cache_dir, ledger, dimensions=3) == expected

    client.embeddings.create.assert_called_once_with(
        model="text-embedding-3-small",
        input=["hello", "world"],
        dimensions=3,
        encoding_format="float",
    )
    original_ledger = ledger.read_bytes()

    record = json.loads(original_ledger)
    assert record["prompt_tokens"] == 2
    assert record["total_tokens"] == 2
    assert record["input_count"] == 2
    assert record["dimensions"] == 3
    assert record["upper_bound_input_tokens"] == 16384
    assert record["usd_per_million_tokens"] == "0.02"
    assert record["requested_at"]
    assert record["price_checked_on"]
    assert record["price_source"]

    client.embeddings.create.reset_mock()
    client.embeddings.create.side_effect = AssertionError("Unexpected provider call")

    assert embed_texts(client, texts, cache_dir, ledger, dimensions=3) == expected

    client.embeddings.create.assert_not_called()
    assert ledger.read_bytes() == original_ledger


def test_corrupt_cache_prevents_requests_for_missing_texts(tmp_path: Path):
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir()
    ledger = tmp_path / "usage.jsonl"
    key = embedding_cache_key("text-embedding-3-small", "cached", 3)
    corrupt_path = cache_dir / f"{key}.json"
    corrupt_path.write_text("{}", encoding="utf-8")

    client = Mock()
    client.max_retries = 0

    with pytest.raises(ValueError):
        embed_texts(
            client,
            ["missing", "cached"],
            cache_dir,
            ledger,
            dimensions=3,
        )

    client.embeddings.create.assert_not_called()
    assert not ledger.exists()
    assert corrupt_path.read_text(encoding="utf-8") == "{}"
