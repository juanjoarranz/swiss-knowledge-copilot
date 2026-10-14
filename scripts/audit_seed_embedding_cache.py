"""Inspect cached seed-query embeddings without requesting or writing vectors."""

import hashlib
import json
from collections import Counter
from pathlib import Path

from knowledge_copilot.evaluation.seed import load_seed
from knowledge_copilot.retrieval.api_usage import EMBEDDING_MODEL
from knowledge_copilot.retrieval.embeddings import (
    embedding_cache_key,
    load_cached_embedding,
)

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    seed_path = ROOT / "data/eval/seed-questions.yaml"
    seed = load_seed(seed_path)
    config = json.loads(
        (ROOT / "configs/vector-index.v1.json").read_text(encoding="utf-8")
    )
    model = config["embedding"]["model"]
    dimensions = config["embedding"]["dimensions"]
    if model != EMBEDDING_MODEL:
        raise ValueError("Embedding model configuration mismatch.")
    if len(seed["questions"]) != 20:
        raise ValueError("This audit requires the original twenty seed questions.")

    counts = Counter()
    for item in seed["questions"]:
        key = embedding_cache_key(model, item["question"], dimensions)
        embedding = load_cached_embedding(
            ROOT / "data/derived/embedding-cache.v1", key, dimensions,
        )
        status = "missing" if embedding is None else "cached"
        counts[status] += 1
        print(f"{item['id']} | {item['language']} | {status}")

    print(f"\nSeed version: {seed['version']}")
    print(f"Seed SHA-256: {hashlib.sha256(seed_path.read_bytes()).hexdigest()}")
    print(f"Embedding model: {model}")
    print(f"Dimensions: {dimensions}")
    print(f"Questions: {len(seed['questions'])}")
    print(f"Cached embeddings: {counts['cached']}")
    print(f"Missing embeddings: {counts['missing']}")
    print("API requests: 0")
    print("Seed embedding cache audit completed.")


if __name__ == "__main__":
    main()
