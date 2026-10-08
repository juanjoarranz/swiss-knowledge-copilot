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
from knowledge_copilot.retrieval.vector_manifest import (
    validate_derived_inputs,
    vector_input_manifest,
)

# 1. Get the repository root using `Path(__file__).resolve().parents[1]`.
ROOT = Path(__file__).resolve().parents[1]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Plan, build, or rebuild vector indexes."
    )

    parser.add_argument(
        "--strategy",
        choices=["a", "b", "both"],
        default="both",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
    )

    parser.add_argument("--allow-paid", action="store_true")

    parser.add_argument("--rebuild", action="store_true")

    args = parser.parse_args()

    return args


def _load_and_validate_config(root: Path) -> tuple[dict, dict, str]:
    # 2. Run `validate_derived_inputs(root)`.
    # -----------------------------------------
    validate_derived_inputs(root)

    # 3. Load and validate the configuration.
    # -----------------------------------------
    with open(root / "configs" / "vector-index.v1.json", "r", encoding="utf-8") as f:
        config = json.load(f)

    # The schema version must be `vector-build.v1`.
    schema_version = config.get("schema_version")
    if schema_version is None or schema_version != "vector-build.v1":
        raise ValueError(
            f"Unsupported schema-version: expected 'vector-build.v1', "
            f"got {schema_version!r}"
        )

    embedding = config.get("embedding")
    if embedding is None:
        raise ValueError("Missing 'embedding' section in vector-index config.")

    # The model must match `EMBEDDING_MODEL`.
    embedding_model = embedding.get("model")
    if embedding_model != EMBEDDING_MODEL:
        raise ValueError(
            f"Embedding model mismatch: expected {EMBEDDING_MODEL!r}, "
            f"got {embedding_model!r}"
        )

    # The encoding format must be `"float"`.
    encoding_format = embedding.get("encoding_format")
    if encoding_format != "float":
        raise ValueError(
            f"Embedding encoding format mismatch: expected 'float', "
            f"got {encoding_format!r}"
        )

    # Batch limits must match the current `embedding_batches` values.
    batch_limits = config.get("batch_limits")
    if batch_limits is None:
        raise ValueError("Missing 'batch_limits' section in vector-index config.")
    max_items = batch_limits.get("max_items")
    if max_items != 64:
        raise ValueError(f"Batch max_items mismatch: expected 64, got {max_items!r}")
    max_tokens = batch_limits.get("max_tokens")
    if max_tokens != 20000:
        raise ValueError(
            f"Batch max_tokens mismatch: expected 20000, got {max_tokens!r}"
        )
    max_input_tokens = batch_limits.get("max_input_tokens")
    if max_input_tokens != 8000:
        raise ValueError(
            f"Batch max_input_tokens mismatch: expected 8000, got {max_input_tokens!r}"
        )

    return config, embedding, embedding_model


def main() -> None:
    """Validate inputs and plan or execute vector-index construction.

    Dry runs print a budget-checked plan without requesting embeddings or
    writing files. Execution reuses valid bundles or builds new ones, requires
    explicit permission for paid requests, and records the build report.
    """
    args = _parse_args()
    config, embedding, embedding_model = _load_and_validate_config(ROOT)

    # 4. Read the Source Units.
    # -----------------------------------------
    source_units = read_source_units(ROOT / "data/derived/source-units.v1.jsonl")

    all_strategies_unique_missing_keys: set[str] = set()
    # 5. Process each selected strategy.
    # -----------------------------------------
    if args.strategy == "both":
        strategies = ["a", "b"]
    else:
        strategies = [args.strategy]

    strategy_results = {}
    prepared_strategies = {}
    embedding_dimensions = embedding.get("dimensions")
    for strategy in strategies:
        # 5.1 Read its Retrieval Units.
        retrieval_units = read_retrieval_units(
            ROOT / f"data/derived/retrieval-units.{strategy}.v1.jsonl"
        )

        # 5.2 Validate them using `build_vector_rows`.
        retrieval_units_vector_rows = build_vector_rows(
            sources=source_units, retrieval_units=retrieval_units
        )

        # 5.3 Compute its manifest with `vector_input_manifest` and the configured dimensions.
        input_manifest = vector_input_manifest(
            root=ROOT, strategy=strategy, dimensions=embedding.get("dimensions")
        )

        # 5.4 Check that the index configuration matches `manifest["inputs"]["index"]`.
        manifest_inputs_index = input_manifest["inputs"]["index"]
        config_index = config["index"]

        # Python supports direct dictionary comparisons.
        # This detects different values, missing keys, and extra keys regardless of order.
        if config_index != manifest_inputs_index:
            raise ValueError(
                f"Index config mismatch: expected {manifest_inputs_index!r}, "
                f"got {config_index!r}"
            )

        # Prepare all strategies before execution
        # =====================================================
        target_folder = ROOT / f"data/derived/vector-index.{strategy}.v1"
        action = None
        missing_keys: list[str] = []

        if target_folder.exists():
            action = "rebuild" if args.rebuild else "reuse"
        else:
            action = "build"

        if action == "reuse":
            # Verify bundle integrity and compare saved rows with current inputs.
            _, loaded_rows = load_vector_bundle(target_folder, input_manifest)
            if loaded_rows != retrieval_units_vector_rows:
                raise ValueError(
                    f"Vector bundle rows mismatch for strategy {strategy}: "
                    "saved rows do not match the current retrieval units."
                )

        if action in ("build", "rebuild"):
            # Validate every text before any paid request and deduplicate missing
            # cache keys across strategies for the global budget check.
            embedding_batches(
                texts=[row["text"] for row in retrieval_units_vector_rows]
            )

            # 5.5 Compute cache keys and look up each unique key with `load_cached_embedding`.
            seen_keys: set[str] = set()
            for retrieval_unit in retrieval_units_vector_rows:
                cache_key = embedding_cache_key(
                    embedding_model, retrieval_unit["text"], embedding_dimensions
                )
                seen_keys.add(cache_key)

            for key in seen_keys:
                embedding_vector = load_cached_embedding(
                    ROOT / "data/derived/embedding-cache.v1",
                    key,
                    embedding_dimensions,
                )

                # 5.6 Count missing keys.
                if embedding_vector is None:
                    missing_keys.append(key)
                    all_strategies_unique_missing_keys.add(key)

        strategy_results[strategy] = {
            "rows": len(retrieval_units_vector_rows),
            "missing_unique": len(missing_keys),
            "input_fingerprint": input_manifest["input_fingerprint"],
            "action": action,
        }

        prepared_strategies[strategy] = {
            "retrieval_units_vector_rows": retrieval_units_vector_rows,
            "input_manifest": input_manifest,
            "target_folder": target_folder,
            "action": action,
        }

    # 7. Read accumulated spending and check the budget with upper_bound_cost and ensure_budget.
    # ---------------------------------------------------------------------------------------------
    # 7.1 upper_bound_cost
    missing_unique_total = len(all_strategies_unique_missing_keys)
    upper_bound_cost = embedding_cost_usd(8192 * missing_unique_total)

    # 7.2 Accumulated spending (USD).
    spent_usd = read_budget_total_usd(ROOT / "data/eval/results/api-usage.v1.jsonl")

    # 7.3 Budget check.
    # ......................................................
    ensure_budget(spent_usd, upper_bound_cost)

    if args.dry_run:
        # 8. Print the final result.
        # -----------------------------------------
        result = {
            "schema_version": "vector-build-plan.v1",
            "model": embedding_model,
            "dimensions": embedding_dimensions,
            "strategies": strategy_results,
            "missing_unique_total": missing_unique_total,
            "spent_usd": str(spent_usd),
            "upper_bound_cost_usd": str(upper_bound_cost),
            "budget_check_passed": True,
        }
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    else:
        # Obtain embeddings for each strategy
        # ==============================================================================================
        if missing_unique_total > 0:
            # If embeddings are missing and --allow-paid is absent, exit with a clear message before creating the client.
            if not args.allow_paid:
                raise SystemExit(
                    f"The cache is missing {missing_unique_total} unique embeddings. "
                    "Run again with --allow-paid to allow paid requests."
                )

            # Share one client across strategies and close it on context exit.
            with create_embedding_client(ROOT / ".env") as embedding_client:
                for strategy, prepared in prepared_strategies.items():
                    action: str = prepared["action"]
                    if action == "reuse":
                        continue
                    embeddings: list[list[float]] = []
                    retrieval_units_vector_rows: list[dict[str, object]] = prepared[
                        "retrieval_units_vector_rows"
                    ]
                    input_manifest: dict[str, object] = prepared["input_manifest"]
                    target_folder: Path = prepared["target_folder"]

                    # Reuse cached vectors and request missing ones in row order.
                    embeddings = embed_texts(
                        client=embedding_client,
                        texts=[
                            retrieval_unit["text"]
                            for retrieval_unit in retrieval_units_vector_rows
                        ],
                        cache_dir=ROOT / "data/derived/embedding-cache.v1",
                        usage_path=ROOT / "data/eval/results/api-usage.v1.jsonl",
                        dimensions=embedding_dimensions,
                    )

                    prepared["embeddings"] = embeddings

        else:  # Load cached vectors in row order without requiring credentials.
            for strategy, prepared in prepared_strategies.items():
                action: str = prepared["action"]
                retrieval_units_vector_rows = prepared["retrieval_units_vector_rows"]

                if action == "reuse":
                    continue

                embeddings: list[list[float]] = []
                for retrieval_unit in retrieval_units_vector_rows:
                    cache_key = embedding_cache_key(
                        embedding_model, retrieval_unit["text"], embedding_dimensions
                    )

                    embedding_vector = load_cached_embedding(
                        ROOT / "data/derived/embedding-cache.v1",
                        cache_key,
                        embedding_dimensions,
                    )

                    if embedding_vector is None:
                        raise ValueError(
                            f"Missing cached embedding for strategy {strategy}: {cache_key}"
                        )

                    embeddings.append(embedding_vector)

                prepared["embeddings"] = embeddings

        # Build and Save the index for each strategy
        # ==============================================================================================
        for strategy, prepared in prepared_strategies.items():
            action = prepared["action"]
            retrieval_units_vector_rows = prepared["retrieval_units_vector_rows"]
            input_manifest = prepared["input_manifest"]
            target_folder = prepared["target_folder"]
            previous_folder = None

            if action == "reuse":
                continue

            # Build a normalized FAISS index from the ordered embeddings.
            vector_index = build_vector_index(prepared["embeddings"])

            # Write a new sibling staging bundle before touching the target.
            directory = target_folder.with_name(
                f"{target_folder.name}.staging-{uuid4()}"
            )

            save_vector_bundle(
                directory,
                vector_index,
                retrieval_units_vector_rows,
                input_manifest,
            )

            # Validate the staged bundle before publication.
            load_vector_bundle(directory, input_manifest)

            # Reject publication if inputs changed during construction.
            generated_input_manifest = vector_input_manifest(
                ROOT, strategy, embedding_dimensions
            )
            if generated_input_manifest != input_manifest:
                raise ValueError(
                    f"Vector input manifest mismatch for strategy {strategy}: "
                    "inputs changed during index construction."
                )

            # Select a unique sibling backup path when rebuilding.
            if action == "rebuild":
                previous_folder = target_folder.with_name(
                    f"{target_folder.name}.previous-{uuid4()}"
                )
                os.replace(target_folder, previous_folder)

            # Move the existing target to its backup path.
            try:
                os.replace(directory, target_folder)
            except OSError:
                # Attempt to restore the previous bundle, then propagate failure.
                if previous_folder is not None:
                    os.replace(previous_folder, target_folder)
                raise

        # Register the result and print it
        # ==============================================================================================
        spent_after_usd = read_budget_total_usd(
            ROOT / "data/eval/results/api-usage.v1.jsonl"
        )

        for strategy, prepared in prepared_strategies.items():
            strategy_results[strategy]["bundle_path"] = (
                prepared["target_folder"].relative_to(ROOT).as_posix()
            )

        result = {
            "schema_version": "vector-build.v1",
            "created_at_utc": datetime.now(UTC).isoformat(),
            "model": embedding_model,
            "dimensions": embedding_dimensions,
            "strategies": strategy_results,
            "spent_before_usd": str(spent_usd),
            "spent_after_usd": str(spent_after_usd),
            "spent_delta_usd": str(spent_after_usd - spent_usd),
        }

        with open(
            ROOT / "data/eval/results/vector-build.v1.json", "w", encoding="utf-8"
        ) as f:
            json.dump(result, f, indent=2)

        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
