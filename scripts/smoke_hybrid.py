import json
from pathlib import Path

from knowledge_copilot.retrieval.api_usage import EMBEDDING_MODEL
from knowledge_copilot.retrieval.bm25 import BM25Index
from knowledge_copilot.retrieval.embeddings import (
    embedding_cache_key,
    load_cached_embedding,
)
from knowledge_copilot.retrieval.hybrid import retrieve_candidates
from knowledge_copilot.retrieval.vector_index import load_vector_bundle
from knowledge_copilot.retrieval.vector_manifest import (
    validate_derived_inputs,
    vector_input_manifest,
)

ROOT = Path(__file__).resolve().parents[1]
QUERY = "Public information about Swiss organizations."


def main() -> None:
    validate_derived_inputs(ROOT)

    config = json.loads(
        (ROOT / "configs/vector-index.v1.json").read_text(encoding="utf-8")
    )
    model = config["embedding"]["model"]
    dimensions = config["embedding"]["dimensions"]

    if model != EMBEDDING_MODEL:
        raise ValueError("Embedding model configuration mismatch.")

    cache_key = embedding_cache_key(model, QUERY, dimensions)
    query_embedding = load_cached_embedding(
        ROOT / "data/derived/embedding-cache.v1",
        cache_key,
        dimensions,
    )
    if query_embedding is None:
        raise ValueError("Smoke query embedding is missing from the cache.")

    for strategy in ("a", "b"):
        manifest = vector_input_manifest(ROOT, strategy, dimensions)
        vector_index, rows = load_vector_bundle(
            ROOT / f"data/derived/vector-index.{strategy}.v1",
            manifest,
        )

        keyword_index = BM25Index({row["retrieval_id"]: row["text"] for row in rows})

        result = retrieve_candidates(
            rows,
            keyword_index,
            vector_index,
            QUERY,
            query_embedding,
            doc_id="fadp",
            language="en",
            k=20,
            rank_constant=60,
        )

        rows_by_id = {row["retrieval_id"]: row for row in rows}

        print(f"\nStrategy: {strategy.upper()}")
        print(f"Indexed units: {len(rows)}")
        print(f"Eligible units: {result['eligible_count']}")
        print(f"Input fingerprint: {manifest['input_fingerprint']}")
        print(f"Timings (ms): {result['timings_ms']}")

        for stage in ("bm25", "vector", "rrf"):
            hits = result[stage]
            print(f"\n{stage.upper()}: {len(hits)} candidates")

            for rank, (retrieval_id, score) in enumerate(hits[:3], start=1):
                row = rows_by_id[retrieval_id]

                assert row["doc_id"] == "fadp"
                assert row["language"] == "en"

                print(f"{rank}. {retrieval_id} | score={score:.6f}")
                print(f"   Source Unit: {row['source_unit_id']}")
                print(f"   Locator: {row['locator']}")
                print(f"   Characters: {row['char_start']}:{row['char_end']}")
                preview = " ".join(row["text"][:180].split())
                print(f"   Preview: {preview}")

    print("\nCached hybrid smoke completed.")


if __name__ == "__main__":
    main()
