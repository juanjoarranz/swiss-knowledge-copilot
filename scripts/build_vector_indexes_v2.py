"""Plan or build isolated v2 FAISS indexes without changing frozen v1 bundles."""

import argparse
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from knowledge_copilot.corpus.storage import read_source_units
from knowledge_copilot.retrieval.api_usage import (
    EMBEDDING_MODEL,
    embedding_cost_usd,
    ensure_budget,
    read_budget_total_usd,
)
from knowledge_copilot.retrieval.embeddings import (
    create_embedding_client,
    embed_texts,
    embedding_batches,
    embedding_cache_key,
    load_cached_embedding,
)
from knowledge_copilot.retrieval.storage import read_retrieval_units
from knowledge_copilot.retrieval.vector_index import (
    build_vector_index,
    build_vector_rows,
    load_vector_bundle,
    save_vector_bundle,
)
from knowledge_copilot.retrieval.vector_manifest_v2 import (
    vector_input_manifest_v2,
)

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data/derived/embedding-cache.v1"
USAGE = ROOT / "data/eval/results/api-usage.v1.jsonl"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strategy", choices=("a", "b", "both"), default="both")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--allow-paid", action="store_true")
    args = parser.parse_args(argv)
    if args.allow_paid and not args.execute:
        parser.error("--allow-paid requires --execute")

    config = json.loads(
        (ROOT / "configs/vector-index.v1.json").read_text(encoding="utf-8")
    )
    embedding = config["embedding"]
    dimensions = embedding["dimensions"]
    if embedding["model"] != EMBEDDING_MODEL or embedding["encoding_format"] != "float":
        raise ValueError("Unsupported v2 embedding configuration")

    sources = read_source_units(ROOT / "data/derived/source-units.v2.jsonl")
    strategies = ("a", "b") if args.strategy == "both" else (args.strategy,)
    prepared = {}
    unique_missing: set[str] = set()

    for strategy in strategies:
        units = read_retrieval_units(
            ROOT / f"data/derived/retrieval-units.{strategy}.v2.jsonl"
        )
        rows = build_vector_rows(sources, units)
        input_manifest = vector_input_manifest_v2(ROOT, strategy, dimensions)
        if config["index"] != input_manifest["inputs"]["index"]:
            raise ValueError("v2 vector configuration does not match the manifest")
        bundle = ROOT / f"data/derived/vector-index.{strategy}.v2"
        if bundle.exists():
            _, saved_rows = load_vector_bundle(bundle, input_manifest)
            if saved_rows != rows:
                raise ValueError(f"v2 vector rows differ for strategy {strategy}")
            missing = set()
        else:
            embedding_batches([row["text"] for row in rows])
            keys = {
                embedding_cache_key(EMBEDDING_MODEL, row["text"], dimensions)
                for row in rows
            }
            missing = {
                key
                for key in keys
                if load_cached_embedding(CACHE, key, dimensions) is None
            }
            unique_missing.update(missing)
        prepared[strategy] = {
            "rows": rows,
            "manifest": input_manifest,
            "bundle": bundle,
            "missing": len(missing),
            "action": "reuse" if bundle.exists() else "build",
        }

    spent_before = read_budget_total_usd(USAGE)
    upper_bound = embedding_cost_usd(8192 * len(unique_missing))
    ensure_budget(spent_before, upper_bound)
    summary = {
        "schema_version": "vector-build.v2",
        "model": EMBEDDING_MODEL,
        "dimensions": dimensions,
        "strategies": {
            strategy: {
                "rows": len(item["rows"]),
                "missing_unique": item["missing"],
                "input_fingerprint": item["manifest"]["input_fingerprint"],
                "action": item["action"],
            }
            for strategy, item in prepared.items()
        },
        "missing_unique_total": len(unique_missing),
        "spent_before_usd": str(spent_before),
        "upper_bound_cost_usd": str(upper_bound),
    }
    if not args.execute:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return
    if unique_missing and not args.allow_paid:
        raise SystemExit(
            "Missing v2 embeddings require explicit --execute --allow-paid."
        )

    client = None
    if unique_missing:
        env_path = ROOT / ".env"
        client = create_embedding_client(env_path if env_path.exists() else None)
    try:
        for strategy, item in prepared.items():
            if item["action"] == "reuse":
                continue
            texts = [row["text"] for row in item["rows"]]
            if client is None:
                vectors = [
                    load_cached_embedding(
                        CACHE,
                        embedding_cache_key(EMBEDDING_MODEL, text, dimensions),
                        dimensions,
                    )
                    for text in texts
                ]
                if any(vector is None for vector in vectors):
                    raise ValueError("v2 embedding cache changed after planning")
            else:
                vectors = embed_texts(client, texts, CACHE, USAGE, dimensions)
            index = build_vector_index(vectors)
            bundle = item["bundle"]
            staging = bundle.with_name(f"{bundle.name}.staging-{uuid4()}")
            save_vector_bundle(staging, index, item["rows"], item["manifest"])
            load_vector_bundle(staging, item["manifest"])
            if vector_input_manifest_v2(ROOT, strategy, dimensions) != item["manifest"]:
                raise ValueError("v2 vector inputs changed during the build")
            os.replace(staging, bundle)
    finally:
        if client is not None:
            client.close()

    summary["spent_after_usd"] = str(read_budget_total_usd(USAGE))
    summary["created_at_utc"] = datetime.now(UTC).isoformat()
    for strategy, item in prepared.items():
        summary["strategies"][strategy]["bundle_path"] = item["bundle"].relative_to(
            ROOT
        ).as_posix()
    report = ROOT / "data/eval/results/vector-build.v2.json"
    report.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
