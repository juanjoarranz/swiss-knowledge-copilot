"""Check real reranking and Source Unit offsets using a cached query embedding."""

import hashlib
import json
from math import isfinite
from pathlib import Path
from time import perf_counter

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from knowledge_copilot.retrieval.api_usage import EMBEDDING_MODEL
from knowledge_copilot.retrieval.bm25 import BM25Index
from knowledge_copilot.retrieval.embeddings import (
    embedding_cache_key,
    load_cached_embedding,
)
from knowledge_copilot.retrieval.hybrid import retrieve_candidates
from knowledge_copilot.retrieval.reranker import rerank_candidates
from knowledge_copilot.retrieval.vector_index import load_vector_bundle
from knowledge_copilot.retrieval.vector_manifest import (
    validate_derived_inputs,
    vector_input_manifest,
)

ROOT = Path(__file__).resolve().parents[1]
QUERY = "Public information about Swiss organizations."


def main() -> None:
    lock_before = hashlib.sha256((ROOT / "uv.lock").read_bytes()).hexdigest()
    validate_derived_inputs(ROOT)
    vector_config = json.loads(
        (ROOT / "configs/vector-index.v1.json").read_text(encoding="utf-8")
    )
    config = json.loads(
        (ROOT / "configs/reranker.v1.json").read_text(encoding="utf-8")
    )
    embedding_model = vector_config["embedding"]["model"]
    dimensions = vector_config["embedding"]["dimensions"]
    if embedding_model != EMBEDDING_MODEL:
        raise ValueError("Embedding model configuration mismatch.")
    if config["device"] != "cpu":
        raise ValueError("This smoke check requires the configured CPU device.")

    query_embedding = load_cached_embedding(
        ROOT / "data/derived/embedding-cache.v1",
        embedding_cache_key(embedding_model, QUERY, dimensions),
        dimensions,
    )
    if query_embedding is None:
        raise ValueError("Smoke query embedding is missing from the cache.")

    source_rows = [
        json.loads(line)
        for line in (ROOT / "data/derived/source-units.v1.jsonl")
        .read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    sources_by_id = {row["unit_id"]: row for row in source_rows}
    started = perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(
        config["model_id"], revision=config["revision"],
        use_fast=True, trust_remote_code=False,
    )
    model = AutoModelForSequenceClassification.from_pretrained(
        config["model_id"], revision=config["revision"],
        use_safetensors=True, trust_remote_code=False,
    ).to(config["device"])
    print(f"Model: {config['model_id']}")
    print(f"Revision: {config['revision']}")
    print(f"PyTorch: {torch.__version__}")
    print(f"Model and tokenizer load time (ms): {(perf_counter() - started) * 1000:.3f}")

    for strategy in ("a", "b"):
        manifest = vector_input_manifest(ROOT, strategy, dimensions)
        vector_index, rows = load_vector_bundle(
            ROOT / f"data/derived/vector-index.{strategy}.v1", manifest,
        )
        keyword_index = BM25Index({row["retrieval_id"]: row["text"] for row in rows})
        retrieved = retrieve_candidates(
            rows, keyword_index, vector_index, QUERY, query_embedding,
            doc_id="fadp", language="en", k=20, rank_constant=60,
        )
        started = perf_counter()
        ranked = rerank_candidates(
            model, tokenizer, QUERY, rows, retrieved["rrf"],
            candidate_limit=config["candidate_limit"],
            batch_size=config["batch_size"],
            max_sequence_tokens=config["max_sequence_tokens"],
            overlap_tokens=config["window_overlap_tokens"],
        )
        elapsed_ms = (perf_counter() - started) * 1000
        selected = retrieved["rrf"][:config["candidate_limit"]]
        assert len(ranked) == len(selected)
        assert {item["retrieval_id"] for item in ranked} == {unit_id for unit_id, _ in selected}
        assert ranked == sorted(ranked, key=lambda item: (-item["score"], item["retrieval_id"]))

        for item in ranked:
            assert item["doc_id"] == "fadp" and item["language"] == "en"
            assert isfinite(item["score"])
            assert selected[item["rrf_rank"] - 1] == (item["retrieval_id"], item["rrf_score"])
            window = item["best_window"]
            source = sources_by_id[item["source_unit_id"]]
            assert window["text"] == item["text"][window["char_start"]:window["char_end"]]
            assert window["text"] == source["text"][window["source_char_start"]:window["source_char_end"]]
            assert window["pair_tokens"] <= config["max_sequence_tokens"]

        print(f"\nStrategy: {strategy.upper()}")
        print(f"Eligible units: {retrieved['eligible_count']}")
        print(f"Fused candidates: {len(retrieved['rrf'])}")
        print(f"Reranked candidates: {len(ranked)}")
        print(f"Retrieval timings (ms): {retrieved['timings_ms']}")
        print(f"Reranking time (ms): {elapsed_ms:.3f}")
        print(f"Scored windows: {sum(item['window_count'] for item in ranked)}")
        for rank, item in enumerate(ranked[:3], start=1):
            window = item["best_window"]
            print(f"{rank}. {item['retrieval_id']} | score={item['score']:.6f} | RRF rank={item['rrf_rank']}")
            print(f"   Locator: {item['locator']}")
            print(f"   Source characters: {window['source_char_start']}:{window['source_char_end']}")
            print(f"   Winning window: {window['text'][:180]!r}")

    assert hashlib.sha256((ROOT / "uv.lock").read_bytes()).hexdigest() == lock_before
    print("\nCached reranked retrieval and source provenance checks passed.")


if __name__ == "__main__":
    main()
