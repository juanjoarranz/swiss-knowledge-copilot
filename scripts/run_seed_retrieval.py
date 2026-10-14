"""Record matched A/B seed rankings using cached embeddings and a local reranker."""

import hashlib
import json
import platform
from datetime import UTC, datetime
from importlib.metadata import version
from math import isfinite
from pathlib import Path
from time import perf_counter

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from knowledge_copilot.evaluation.seed import load_seed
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


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    # 1. Validate the inputs and require all twenty cached query embeddings.
    # Fail before running retrieval if the seed set or derived corpus is invalid.
    seed_path = ROOT / "data/eval/seed-questions.yaml"
    seed = load_seed(seed_path)
    if len(seed["questions"]) != 20:
        raise ValueError("Expected the original twenty seed questions.")
    validate_derived_inputs(ROOT)

    # Keep the embedding model, vector dimensions, and CPU reranker settings fixed.
    config = json.loads((ROOT / "configs/reranker.v1.json").read_text(encoding="utf-8"))
    vector_config = json.loads(
        (ROOT / "configs/vector-index.v1.json").read_text(encoding="utf-8")
    )
    dimensions = vector_config["embedding"]["dimensions"]
    embedding_model = vector_config["embedding"]["model"]
    if embedding_model != EMBEDDING_MODEL or config["device"] != "cpu":
        raise ValueError("Expected the fixed embedding model and CPU reranker.")

    # Reuse existing query vectors; this script does not request new embeddings.
    # Keep their cache keys as provenance for the final report.
    query_vectors = {}
    query_keys = {}
    for question in seed["questions"]:
        key = embedding_cache_key(embedding_model, question["question"], dimensions)
        vector = load_cached_embedding(
            ROOT / "data/derived/embedding-cache.v1",
            key,
            dimensions,
        )
        if vector is None:
            raise ValueError(f"Missing cached query embedding: {question['id']}")
        query_vectors[question["id"]] = vector
        query_keys[question["id"]] = key

    # Load and validate each A/B vector bundle against its expected input manifest.
    # Build a matching BM25 index from the same retrieval units for hybrid search.
    bundles = {}
    manifests = {}
    for strategy in ("a", "b"):
        manifest = vector_input_manifest(ROOT, strategy, dimensions)
        index, rows = load_vector_bundle(
            ROOT / f"data/derived/vector-index.{strategy}.v1",
            manifest,
        )
        bundles[strategy] = (
            index,
            rows,
            BM25Index({row["retrieval_id"]: row["text"] for row in rows}),
        )
        manifests[strategy] = manifest

    # Original source texts let us verify each winning window's source offsets.
    source_rows = [
        json.loads(line)
        for line in (ROOT / "data/derived/source-units.v1.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    ]
    sources_by_id = {row["unit_id"]: row for row in source_rows}

    # Snapshot the API usage ledger to check that the run leaves it unchanged.
    ledger_path = ROOT / "data/eval/results/api-usage.v1.jsonl"
    ledger_before = ledger_path.read_bytes()

    # 2. Load the tokenizer and reranker once, then reuse them for all forty cases.
    # Measure startup separately from each question's retrieval/reranking time.
    started = perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(
        config["model_id"],
        revision=config["revision"],
        use_fast=True,
        trust_remote_code=False,
    )
    model = AutoModelForSequenceClassification.from_pretrained(
        config["model_id"],
        revision=config["revision"],
        use_safetensors=True,
        trust_remote_code=False,
    ).to(config["device"])
    load_ms = (perf_counter() - started) * 1000

    # 3. Run all twenty questions against A and B: twenty x two = forty cases.
    records = []
    for strategy, (vector_index, rows, keyword_index) in bundles.items():
        rows_by_id = {row["retrieval_id"]: row for row in rows}
        for question in seed["questions"]:
            started_total = perf_counter()

            # Search the whole corpus, including both languages: no document,
            # language, or publisher filters are passed. Expected evidence from
            # the seed annotations is not used to guide or restrict retrieval.
            # BM25 and vector search each return up to twenty hits; reciprocal
            # rank fusion (RRF) combines their ranks rather than their raw scores.
            retrieved = retrieve_candidates(
                rows,
                keyword_index,
                vector_index,
                question["question"],
                query_vectors[question["id"]],
                k=20,
                rank_constant=60,
            )

            # Rerank the leading RRF candidates using the configured text windows.
            started = perf_counter()
            reranked = rerank_candidates(
                model,
                tokenizer,
                question["question"],
                rows,
                retrieved["rrf"],
                candidate_limit=config["candidate_limit"],
                batch_size=config["batch_size"],
                max_sequence_tokens=config["max_sequence_tokens"],
                overlap_tokens=config["window_overlap_tokens"],
            )
            rerank_ms = (perf_counter() - started) * 1000
            total_ms = (perf_counter() - started_total) * 1000

            # Reranking must preserve the selected candidates and sort by score.
            selected = retrieved["rrf"][: config["candidate_limit"]]
            assert len(reranked) == len(selected)
            assert {item["retrieval_id"] for item in reranked} == {
                unit_id for unit_id, _ in selected
            }
            assert reranked == sorted(
                reranked, key=lambda item: (-item["score"], item["retrieval_id"])
            )

            # Check finite scores, token limits, and exact winning-window text
            # against both the retrieval unit and its original source unit.
            for item in reranked:
                window = item["best_window"]
                source = sources_by_id[item["source_unit_id"]]
                assert isfinite(item["score"])
                assert window["pair_tokens"] <= config["max_sequence_tokens"]
                assert (
                    window["text"]
                    == item["text"][window["char_start"] : window["char_end"]]
                )
                assert (
                    window["text"]
                    == source["text"][
                        window["source_char_start"] : window["source_char_end"]
                    ]
                )

            # 4. Preserve all four stages: BM25, vector, RRF, and reranked.
            # Retain text and provenance with each hit so rank changes can be
            # inspected later; reranked hits also include their winning windows.
            rankings = {}
            for stage in ("bm25", "vector", "rrf"):
                rankings[stage] = [
                    {**rows_by_id[unit_id], "rank": rank, "score": score}
                    for rank, (unit_id, score) in enumerate(retrieved[stage], start=1)
                ]
            rankings["reranked"] = [
                {**item, "rank": rank} for rank, item in enumerate(reranked, start=1)
            ]

            # Record each case's rankings, query cache key, timings, and number
            # of scored windows. Print a short progress line after every case.
            records.append(
                {
                    "strategy": strategy,
                    "question_id": question["id"],
                    "question": question["question"],
                    "language": question["language"],
                    "category": question["category"],
                    "query_embedding_cache_key": query_keys[question["id"]],
                    "eligible_count": retrieved["eligible_count"],
                    "rankings": rankings,
                    "timings_ms": {
                        **retrieved["timings_ms"],
                        "reranker": rerank_ms,
                        "pipeline_total": total_ms,
                    },
                    "scored_window_count": sum(
                        item["window_count"] for item in reranked
                    ),
                }
            )
            print(
                f"{strategy.upper()} | {question['id']} | "
                f"BM25={len(retrieved['bm25'])} | vector={len(retrieved['vector'])} | "
                f"RRF={len(retrieved['rrf'])} | reranked={len(reranked)} | "
                f"reranker_ms={rerank_ms:.1f}",
                flush=True,
            )

    # Confirm the complete A/B run and an unchanged API usage ledger.
    assert len(records) == 40
    assert ledger_path.read_bytes() == ledger_before

    # 5. Record settings, dependency versions, index manifests, and file hashes.
    # These fingerprints identify the inputs and implementation used for this run.
    timestamp = datetime.now(UTC)
    tracked_inputs = (
        "uv.lock",
        "configs/reranker.v1.json",
        "configs/vector-index.v1.json",
        "scripts/run_seed_retrieval.py",
        "src/knowledge_copilot/retrieval/bm25.py",
        "src/knowledge_copilot/retrieval/keyword.py",
        "src/knowledge_copilot/retrieval/filters.py",
        "src/knowledge_copilot/retrieval/fusion.py",
        "src/knowledge_copilot/retrieval/hybrid.py",
        "src/knowledge_copilot/retrieval/reranker.py",
        "src/knowledge_copilot/retrieval/rerank_windows.py",
        "src/knowledge_copilot/utils/validations.py",
    )
    report = {
        "schema_version": "seed-retrieval.build-10.v1",
        "created_at_utc": timestamp.isoformat(),
        "seed_version": seed["version"],
        "seed_sha256": file_hash(seed_path),
        "settings": {
            "branch_k": 20,
            "rrf_rank_constant": 60,
            "filters": {"doc_id": None, "language": None, "publisher": None},
            "embedding": vector_config["embedding"],
            "reranker": config,
        },
        "runtime": {
            "python": platform.python_version(),
            "packages": {
                name: version(name)
                for name in (
                    "torch",
                    "transformers",
                    "tokenizers",
                    "sentencepiece",
                    "numpy",
                    "faiss-cpu",
                )
            },
            "cpu_threads": torch.get_num_threads(),
            "model_and_tokenizer_load_ms": load_ms,
        },
        "files_sha256": {
            relative: file_hash(ROOT / relative) for relative in tracked_inputs
        },
        "index_manifests": manifests,
        "api_usage_ledger_sha256": file_hash(ledger_path),
        "api_requests": 0,
        "records": records,
    }

    # Write a timestamped JSON report in data/eval/results to keep every run.
    # Exclusive creation ("x") prevents overwrites; allow_nan=False rejects
    # non-finite numbers so the report remains valid JSON.
    output = (
        ROOT
        / "data/eval/results"
        / (f"seed-retrieval.build-10.{timestamp.strftime('%Y%m%dT%H%M%S%fZ')}.json")
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        stream.write(
            json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        )
    print(f"\nResults: {output}")
    print("Cases: 40")
    print("API requests: 0; usage ledger unchanged.")
    print("Matched seed retrieval run completed.")


if __name__ == "__main__":
    main()
