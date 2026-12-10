"""Verify that the demo can embed queries without touching the disk cache."""

from contextlib import nullcontext
from unittest.mock import Mock, call

import pytest

from knowledge_copilot.generation import runtime
from knowledge_copilot.retrieval import embeddings

QUESTION = "What does the charter require?"
CACHE_FUNCTIONS = (
    "embedding_cache_key",
    "load_cached_embedding",
    "save_cached_embedding",
)


@pytest.fixture
def batch_request_without_cache(monkeypatch):
    cache = Mock()
    for name in CACHE_FUNCTIONS:
        operation = getattr(cache, name)
        operation.side_effect = AssertionError(f"Unexpected cache operation: {name}")
        monkeypatch.setattr(embeddings, name, operation)

    batch_request = Mock(side_effect=[[[1.0, 0.0]], [[0.0, 1.0]]])
    monkeypatch.setattr(embeddings, "request_embedding_batch", batch_request)
    return batch_request


def test_repeated_requests_get_fresh_embeddings(batch_request_without_cache, tmp_path):
    client = Mock()
    ledger = tmp_path / "usage.jsonl"

    first = embeddings.embed_texts(client, [QUESTION], None, ledger, dimensions=2)
    second = embeddings.embed_texts(client, [QUESTION], None, ledger, dimensions=2)

    assert first == [[1.0, 0.0]]
    assert second == [[0.0, 1.0]]
    request = call(client=client, texts=[QUESTION], usage_path=ledger, dimensions=2)
    assert batch_request_without_cache.call_args_list == [request, request]


def test_all_uncached_texts_are_validated_before_dispatch(
    batch_request_without_cache, tmp_path
):
    ledger = tmp_path / "usage.jsonl"

    with pytest.raises(ValueError):
        embeddings.embed_texts(Mock(), [QUESTION, ""], None, ledger, dimensions=2)

    batch_request_without_cache.assert_not_called()


def test_empty_uncached_inputs_do_not_call_the_provider(
    batch_request_without_cache, tmp_path
):
    ledger = tmp_path / "usage.jsonl"

    assert embeddings.embed_texts(Mock(), [], None, ledger, dimensions=2) == []
    batch_request_without_cache.assert_not_called()


def test_runtime_passes_no_cache_directory_when_disabled(monkeypatch, tmp_path):
    client = Mock()
    cache_free_embedding = Mock(return_value=[[1.0, 0.0]])
    resources = {
        "embedding_dimensions": 2,
        "keyword_index": object(),
        "vector_index": object(),
        "rows": [],
        "sources_by_id": {},
        "input_manifest": {"input_fingerprint": "offline-fingerprint"},
    }
    retrieve = Mock(return_value={"candidates": [], "eligible_count": 0})
    monkeypatch.setattr(runtime, "load_answer_resources", Mock(return_value=resources))
    monkeypatch.setattr(runtime, "embed_texts", cache_free_embedding)
    monkeypatch.setattr(runtime, "retrieve_answer_candidates", retrieve)
    monkeypatch.setattr(runtime, "answer_from_candidates", Mock(return_value={}))

    runtime.answer_question(
        QUESTION,
        root=tmp_path,
        client_factory=lambda _env_path: nullcontext(client),
        language="en",
        strategy="a",
        retrieval_path="vector",
        cache_query_embeddings=False,
    )

    cache_free_embedding.assert_called_once_with(
        client,
        texts=[QUESTION],
        cache_dir=None,
        usage_path=tmp_path / "data/eval/results/api-usage.v1.jsonl",
        dimensions=2,
    )
    assert retrieve.call_args.kwargs["query_embedding"] == [1.0, 0.0]
