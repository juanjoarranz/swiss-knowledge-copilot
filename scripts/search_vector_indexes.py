import argparse
import json
import sys
from pathlib import Path

from knowledge_copilot.retrieval.api_usage import (
    EMBEDDING_MODEL,
    read_budget_total_usd,
)
from knowledge_copilot.retrieval.embeddings import (
    create_embedding_client,
    embed_texts,
    embedding_cache_key,
    load_cached_embedding,
)
from knowledge_copilot.retrieval.vector_index import (
    load_vector_bundle,
    search_vector_index,
)
from knowledge_copilot.retrieval.vector_manifest import (
    validate_derived_inputs,
    vector_input_manifest,
)

# Resolve paths relative to the repository, regardless of the working directory.
ROOT = Path(__file__).resolve().parents[1]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Query the indexes with language and document filters."
    )

    parser.add_argument(
        "--strategy",
        choices=["a", "b", "both"],
        default="a",
    )

    parser.add_argument("--query", metavar="TEXT", required=True)

    parser.add_argument(
        "--k",
        metavar="INTEGER",
        type=int,
        default=5,
    )

    parser.add_argument(
        "--language",
        choices=["en", "fr"],
        required=False,
    )

    parser.add_argument("--doc-id", metavar="TEXT", required=False)

    parser.add_argument("--allow-paid", action="store_true")

    args = parser.parse_args()

    # Validate without stripping the query used for caching and embedding.
    if not args.query.strip():
        parser.error("--query must not be empty or contain only whitespace.")
    if args.k < 1:
        parser.error("--k must be greater than or equal to one.")

    return args


def _load_and_validate_config(root: Path) -> tuple[dict, dict, str]:
    # Load the embedding settings shared with index construction.
    with open(root / "configs" / "vector-index.v1.json", "r", encoding="utf-8") as f:
        config = json.load(f)

    embedding = config.get("embedding")
    if embedding is None:
        raise ValueError("Missing 'embedding' section in vector-index config.")

    # Reject a model that differs from the embedding implementation.
    embedding_model = embedding.get("model")
    if embedding_model != EMBEDDING_MODEL:
        raise ValueError(
            f"Embedding model mismatch: expected {EMBEDDING_MODEL!r}, "
            f"got {embedding_model!r}"
        )

    return config, embedding, embedding_model


def main() -> None:
    args = _parse_args()

    # 1. Reject stale derived inputs before loading any index.
    validate_derived_inputs(ROOT)

    # 2. Load the configuration and verify the embedding model.
    _, embedding, embedding_model = _load_and_validate_config(ROOT)

    # 3. Validate and load every selected bundle before any paid request.
    search_result_strategies = {}
    indexes = {}
    embedding_dimensions = embedding["dimensions"]
    strategies = ["a", "b"] if args.strategy == "both" else [args.strategy]
    for strategy in strategies:
        input_manifest = vector_input_manifest(ROOT, strategy, embedding_dimensions)

        # Compare the saved bundle with the current input manifest.
        target_folder = ROOT / f"data/derived/vector-index.{strategy}.v1"
        index, loaded_rows = load_vector_bundle(target_folder, input_manifest)
        indexes[strategy] = {"index": index, "rows": loaded_rows}

    # 4. Look up the exact query by model, text, and dimensions.
    # Reuse cache hits without a client; request and log misses only with permission.
    query = args.query
    query_cache_key = embedding_cache_key(embedding_model, query, embedding_dimensions)
    cached_embedding = load_cached_embedding(
        ROOT / "data/derived/embedding-cache.v1", query_cache_key, embedding_dimensions
    )
    spent_before = read_budget_total_usd(ROOT / "data/eval/results/api-usage.v1.jsonl")

    query_cache_hit = cached_embedding is not None

    if cached_embedding is not None:
        query_embedding = cached_embedding
    else:
        if not args.allow_paid:
            raise ValueError(
                "Query embedding not found in cache. Rerun with --allow-paid "
                "to allow a paid embedding API request."
            )
        else:
            with create_embedding_client(ROOT / ".env") as embedding_client:
                query_embedding = embed_texts(
                    client=embedding_client,
                    texts=[query],
                    cache_dir=ROOT / "data/derived/embedding-cache.v1",
                    usage_path=ROOT / "data/eval/results/api-usage.v1.jsonl",
                    dimensions=embedding_dimensions,
                )[0]

    spent_after = read_budget_total_usd(ROOT / "data/eval/results/api-usage.v1.jsonl")

    # 5. Select positions matching all supplied filters for each strategy.
    # None allows every row; an empty set allows none.
    for strategy in strategies:
        index = indexes[strategy]["index"]
        rows = indexes[strategy]["rows"]

        if args.doc_id is None and args.language is None:
            eligible_rows = None
            eligible_count = len(rows)
        else:
            eligible_rows = {
                position
                for position, row in enumerate(rows)
                if (args.doc_id is None or row["doc_id"] == args.doc_id)
                and (args.language is None or row["language"] == args.language)
            }
            eligible_count = len(eligible_rows)

        # 6. Select the top k eligible (row position, score) pairs.
        tuple_query_results = search_vector_index(
            index, query_embedding, k=args.k, eligible_rows=eligible_rows
        )

        # 7. Map positions to metadata, preserving relevance order and one-based ranks.
        results = []
        for idx, (row_number, score) in enumerate(tuple_query_results):
            row = rows[row_number]
            result = {
                "rank": idx + 1,
                "score": score,
                "retrieval_id": row["retrieval_id"],
                "source_unit_id": row["source_unit_id"],
                "doc_id": row["doc_id"],
                "language": row["language"],
                "locator": row["locator"],
                "char_start": row["char_start"],
                "char_end": row["char_end"],
                "text_preview": row["text"][:240],
                "source": row["source"],
            }
            results.append(result)

        search_result_strategies[strategy] = {
            "eligible_count": eligible_count,
            "results": results,
        }

    # Print the search report without persisting a result file.
    search_result = {
        "schema_version": "vector-search.v1",
        "query": query,
        "model": embedding_model,
        "dimensions": embedding_dimensions,
        "query_cache_hit": query_cache_hit,
        "cost_delta_usd": str(spent_after - spent_before),
        "strategies": search_result_strategies,
    }

    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(search_result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
