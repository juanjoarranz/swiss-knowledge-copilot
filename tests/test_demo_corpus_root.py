"""Verify that the runtime can serve a frozen artifact tree from a separate root."""

from contextlib import nullcontext
from unittest.mock import Mock

from knowledge_copilot.generation import runtime


def test_runtime_uses_the_frozen_tree_only_for_corpus_resources(monkeypatch, tmp_path):
    app_root = tmp_path / "app"
    app_root.mkdir()
    env_path = app_root / ".env"
    env_path.touch()
    corpus_root = tmp_path / "frozen-corpus"
    client = Mock()
    client_factory = Mock(return_value=nullcontext(client))
    resources = {
        "embedding_dimensions": 2,
        "keyword_index": object(),
        "vector_index": object(),
        "rows": [],
        "sources_by_id": {},
        "input_manifest": {"input_fingerprint": "frozen-fingerprint"},
    }
    load_resources = Mock(return_value=resources)
    embed = Mock(return_value=[[1.0, 0.0]])
    generate = Mock(return_value={})
    retrieve = Mock(return_value={"candidates": [], "eligible_count": 0})
    monkeypatch.setattr(runtime, "load_answer_resources", load_resources)
    monkeypatch.setattr(runtime, "embed_texts", embed)
    monkeypatch.setattr(runtime, "retrieve_answer_candidates", retrieve)
    monkeypatch.setattr(runtime, "answer_from_candidates", generate)

    result = runtime.answer_question(
        "What does the charter require?",
        root=app_root,
        corpus_root=corpus_root,
        client_factory=client_factory,
        language="en",
        strategy="a",
        retrieval_path="vector",
        corpus_version="v2",
        cache_query_embeddings=False,
    )

    load_resources.assert_called_once_with(corpus_root, "a", corpus_version="v2")
    client_factory.assert_called_once_with(env_path)
    usage_path = app_root / "data/eval/results/api-usage.v1.jsonl"
    assert embed.call_args.kwargs["usage_path"] == usage_path
    assert generate.call_args.kwargs["usage_path"] == usage_path
    assert result["retrieval"]["input_fingerprint"] == "frozen-fingerprint"
