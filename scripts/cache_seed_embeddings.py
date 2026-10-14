import argparse
import json
from collections import Counter
from pathlib import Path

from knowledge_copilot.evaluation.seed import load_seed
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

# Get the repository root
ROOT = Path(__file__).resolve().parents[1]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Cache embeddings for the original twenty seed questions."
    )
    parser.add_argument("--allow-paid", action="store_true")
    args = parser.parse_args()
    return args


def main() -> None:
    """Cache embeddings for the original twenty seed questions and report usage cost."""
    args = _parse_args()

    # Load the questions with `load_seed` and the dimensions from `configs/vector-index.v1.json`.
    seed_path = ROOT / "data/eval/seed-questions.yaml"
    seed = load_seed(seed_path)
    if len(seed["questions"]) != 20:
        raise ValueError("Expected the original twenty seed questions.")

    # Check that the configured model matches `EMBEDDING_MODEL`.
    config = json.loads(
        (ROOT / "configs/vector-index.v1.json").read_text(encoding="utf-8")
    )
    model = config["embedding"]["model"]
    dimensions = config["embedding"]["dimensions"]
    if model != EMBEDDING_MODEL:
        raise ValueError("Embedding model configuration mismatch.")

    # Extract the exact texts, preserving their order.
    texts = [item["question"] for item in seed["questions"]]

    # Count missing embeddings for texts.
    counts = Counter()
    for text in texts:
        key = embedding_cache_key(model, text, dimensions)
        embedding = load_cached_embedding(
            ROOT / "data/derived/embedding-cache.v1",
            key,
            dimensions,
        )
        status = "missing" if embedding is None else "cached"
        counts[status] += 1
    missing_embeddings = counts["missing"]

    # If no embeddings are missing, print a message and finish.
    if missing_embeddings == 0:
        print("All seed query embeddings are already cached.")
        return

    # If embeddings are missing and `--allow-paid` was not specified, exit with a clear message.
    if not args.allow_paid:
        raise SystemExit(
            "Missing seed query embeddings; use --allow-paid to request them."
        )

    # Read the cumulative usage.
    ledger = ROOT / "data/eval/results/api-usage.v1.jsonl"
    spent_before = read_budget_total_usd(ledger)

    with create_embedding_client(ROOT / ".env") as client:
        vectors = embed_texts(
            client,
            texts,
            cache_dir=ROOT / "data/derived/embedding-cache.v1",
            usage_path=ROOT / "data/eval/results/api-usage.v1.jsonl",
            dimensions=dimensions,
        )

    # Check that twenty vectors were received, all with the configured dimensions.
    if len(vectors) != 20:
        raise ValueError(f"Expected 20 embedding vectors, received {len(vectors)}.")

    for index, vector in enumerate(vectors):
        if len(vector) != dimensions:
            raise ValueError(
                f"Embedding vector {index} has {len(vector)} dimensions; expected {dimensions}."
            )

    # Read usage again and print the number of vectors and the recorded cost difference.
    spent_after = read_budget_total_usd(ledger)

    report = {
        "number_of_vectors": len(vectors),
        "cost_delta_usd": str(spent_after - spent_before),
    }

    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
