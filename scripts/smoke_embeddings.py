import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

import numpy as np

from knowledge_copilot.retrieval.api_usage import (
    EMBEDDING_MODEL,
    read_budget_total_usd,
)
from knowledge_copilot.retrieval.embeddings import (
    create_embedding_client,
    embed_texts,
)
from knowledge_copilot.retrieval.vector_index import normalized_matrix


def main() -> None:
    """Run the embedding smoke check with explicit ``--allow-paid`` consent.

    Embed two English/French sample texts, verify cache reuse without provider
    calls or ledger changes, and check the normalized matrix shape and unit
    vector norms. Write a JSON report with the recorded cost delta and print
    the check results. Initial cache misses may incur API charges.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--allow-paid", action="store_true")
    args = parser.parse_args()

    if not args.allow_paid:
        parser.error("--allow-paid is required for this API smoke check")

    root = Path(__file__).resolve().parents[1]
    cache_dir = root / "data/derived/embedding-cache.v1"
    ledger = root / "data/eval/results/api-usage.v1.jsonl"
    report_path = root / "data/eval/results/embedding-smoke.v1.json"

    texts = [
        "Public information about Swiss organizations.",
        "Informations publiques sur les organisations suisses.",
    ]
    dimensions = 1536
    spent_before = read_budget_total_usd(ledger)

    with create_embedding_client(root / ".env") as client:
        vectors = embed_texts(
            client,
            texts,
            cache_dir,
            ledger,
            dimensions=dimensions,
        )
        ledger_after_request = ledger.read_bytes()

        with patch.object(
            client.embeddings,
            "create",
            side_effect=AssertionError("Cache reuse triggered a provider call"),
        ):
            cached_vectors = embed_texts(
                client,
                texts,
                cache_dir,
                ledger,
                dimensions=dimensions,
            )

    assert cached_vectors == vectors
    assert ledger.read_bytes() == ledger_after_request

    matrix = normalized_matrix(vectors)
    assert matrix.shape == (2, dimensions)
    np.testing.assert_allclose(
        np.linalg.norm(matrix, axis=1),
        np.ones(2),
        atol=1e-6,
    )

    spent_after = read_budget_total_usd(ledger)
    report = {
        "schema_version": "embedding-smoke.v1",
        "checked_at": datetime.now(UTC).isoformat(),
        "model": EMBEDDING_MODEL,
        "dimensions": dimensions,
        "input_count": len(texts),
        "texts": texts,
        "usage_ledger": ledger.relative_to(root).as_posix(),
        "cost_before_usd": str(spent_before),
        "cost_after_usd": str(spent_after),
        "cost_delta_usd": str(spent_after - spent_before),
        "cache_reuse_passed": True,
        "normalization_passed": True,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(report, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Embedding matrix shape: {matrix.shape}")
    print(f"Recorded cost delta USD: {spent_after - spent_before}")
    print("Cache reuse without provider calls: OK")
    print("Embedding API smoke check passed")


if __name__ == "__main__":
    main()
