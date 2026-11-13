"""Run and record the declared reserved retrieval evaluation exactly once."""

import json
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

from run_development_evaluation import load_frozen_golden_set

from knowledge_copilot.evaluation.reserved_comparison import compare_reserved_run_set
from knowledge_copilot.evaluation.reserved_execution import run_reserved_evaluation_plan
from knowledge_copilot.evaluation.reserved_inputs import prepare_reserved_inputs
from knowledge_copilot.evaluation.reserved_plan import build_reserved_evaluation_plan
from knowledge_copilot.evaluation.reserved_run_set import build_reserved_run_set
from knowledge_copilot.evaluation.retrieval_batch import evaluate_retrieval_batch
from knowledge_copilot.evaluation.retrieval_question import evaluate_retrieval_question
from knowledge_copilot.generation.rerank_backend import load_rerank_operation
from knowledge_copilot.generation.resources import load_answer_resources
from knowledge_copilot.generation.retrieval import retrieve_answer_candidates
from knowledge_copilot.retrieval.fragmentation import RetrievalUnit
from knowledge_copilot.utils.fingerprint import canonical_sha256

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = "data/eval/results"


def run_retrieval(plan, prepared_inputs, resources, rerank, reranker_config) -> dict:
    """Adapt real retrieval to the reserved runner and capture run provenance."""
    # Cache keys identify the embedding model, dimensions and exact question text.
    # Hash the keys rather than serializing every query vector into the run context.
    query_cache_fingerprint = canonical_sha256(
        prepared_inputs["query_embedding_cache_keys"]
    )
    run_contexts = {}

    # The reserved runner invokes this callback once per unique declared run.
    # This closure reuses the loaded resources and collects each run's context.
    def execute_run(*, run, questions, query_vectors):
        settings = run["settings"]
        retrieval_path = run["retrieval_path"]
        started = perf_counter()

        def retrieve_question(question):
            # BM25 needs no query vector; only the reranked path gets the reranker.
            # None filters keep the entire EN/FR Corpus eligible for both paths.
            retrieved = retrieve_answer_candidates(
                question["question"],
                resources["rows"],
                retrieval_path=retrieval_path,
                branch_k=settings["branch_k"],
                rrf_rank_constant=settings["rrf_rank_constant"],
                keyword_index=resources["keyword_index"],
                vector_index=resources["vector_index"],
                query_embedding=(
                    None if retrieval_path == "bm25" else query_vectors[question["id"]]
                ),
                rerank=rerank if retrieval_path == "reranked" else None,
                doc_id=None,
                source_language=None,
                publisher=None,
            )

            # Metrics consume domain records, not the retrieval engine's dictionaries.
            # ** unpacks the selected fields into RetrievalUnit keyword arguments.
            units = [
                RetrievalUnit(
                    **{
                        field: candidate[field]
                        for field in (
                            "retrieval_id",
                            "source_unit_id",
                            "locator",
                            "doc_id",
                            "language",
                            "text",
                            "char_start",
                            "char_end",
                        )
                    }
                )
                for candidate in retrieved["candidates"]
            ]

            # Measure evidence at the declared metric depth while retaining all
            # candidates, scores and any reranking windows for later inspection.
            return {
                **evaluate_retrieval_question(
                    question, units, k=settings["metric_top_k"]
                ),
                "eligible_count": retrieved["eligible_count"],
                "retrieved_candidates": deepcopy(retrieved["candidates"]),
            }

        # Time retrieval plus metric calculation for the complete question batch.
        # Resource loading and fingerprint bookkeeping are outside this interval.
        batch_result = evaluate_retrieval_batch(questions, retrieve_question)
        total_ms = (perf_counter() - started) * 1000

        # Both paths share retrieval inputs and query-cache provenance; only
        # A/Reranked depends on the reranker configuration.
        fingerprints = {
            "retrieval_inputs": canonical_sha256(resources["input_manifest"]),
            "query_embedding_cache_keys": query_cache_fingerprint,
        }
        if retrieval_path == "reranked":
            fingerprints["reranker_config"] = canonical_sha256(reranker_config)

        run_contexts[run["run_id"]] = {
            "input_fingerprints": fingerprints,
            "timings_ms": {"total": total_ms},
        }

        return batch_result

    # Delegate plan validation, execution order and independent input copies to
    # the reserved runner. Return reports and contexts separately for the builder.
    execution = run_reserved_evaluation_plan(plan, prepared_inputs, execute_run)

    return {"execution_result": execution, "run_contexts": run_contexts}


def main() -> None:
    """Verify inputs, load A once, execute the approved runs and persist results."""
    # Refuse another measurement before reading questions or loading resources.
    # The lock also blocks retries after a claimed run fails before writing JSON.
    results_dir = ROOT / RESULTS_DIR
    if list(results_dir.glob("reserved-retrieval-evaluation.v1.*.json")):
        raise FileExistsError(
            "Reserved retrieval results already exist; refusing a rerun."
        )

    lock_path = results_dir / "reserved-retrieval-evaluation.v1.lock"
    if lock_path.exists():
        raise FileExistsError(
            "Reserved retrieval was already claimed; refusing a rerun."
        )

    # Rebuild the expected plan from the latest timestamped human selection.
    # Exact equality prevents silently changing the candidate, control or settings.
    plan = json.loads(
        (results_dir / "reserved-retrieval-plan.v1.json").read_text(encoding="utf-8")
    )
    selection_paths = sorted(
        results_dir.glob("development-retrieval-selection.v1.*.json")
    )
    if not selection_paths:
        raise ValueError("No declared development selection exists.")

    selection = json.loads(selection_paths[-1].read_text(encoding="utf-8"))
    if plan != build_reserved_evaluation_plan(selection):
        raise ValueError(
            "Reserved plan does not match the current development selection."
        )

    # The reserved comparator is specifically defined for this ordered pair.
    if [run["run_id"] for run in plan["unique_runs"]] != [
        "reserved.a.reranked",
        "reserved.a.bm25",
    ]:
        raise ValueError(
            "This comparison requires the approved A/Reranked and A/BM25 plan."
        )

    # Verify the frozen Golden Set, then read reserved vectors from the cache.
    # Missing embeddings are a preparation error, not permission for API calls.
    golden_set, freeze_manifest = load_frozen_golden_set(ROOT)
    embedding = json.loads(
        (ROOT / "configs/vector-index.v1.json").read_text(encoding="utf-8")
    )["embedding"]
    prepared_inputs = prepare_reserved_inputs(
        golden_set,
        freeze_manifest,
        plan,
        embedding_model=embedding["model"],
        dimensions=embedding["dimensions"],
        cache_dir=ROOT / "data/derived/embedding-cache.v1",
    )
    if prepared_inputs["missing_question_ids"]:
        raise ValueError(
            f"Reserved query embeddings are incomplete: {prepared_inputs['missing_question_ids']}."
        )

    # Load strategy A's keyword/vector indexes and one reranker for both batches.
    reranker_config = json.loads(
        (ROOT / "configs/reranker.v1.json").read_text(encoding="utf-8")
    )
    resources = load_answer_resources(ROOT, "a")
    rerank = load_rerank_operation(reranker_config)

    # Snapshot the ledger so the local measurement cannot silently add API usage.
    usage_path = results_dir / "api-usage.v1.jsonl"
    usage_before = usage_path.read_bytes()

    # One UTC timestamp links the output filename and every run record.
    created_at = datetime.now(UTC)
    output_path = results_dir / (
        "reserved-retrieval-evaluation.v1."
        f"{created_at.strftime('%Y%m%dT%H%M%S%fZ')}.json"
    )

    # Exclusive creation makes the claim fail if another process already took it.
    # Keep this file even on failure: a partial measurement is not a fresh test.
    results_dir.mkdir(parents=True, exist_ok=True)
    with lock_path.open("x", encoding="utf-8") as stream:
        stream.write(
            json.dumps(
                {
                    "plan_fingerprint": plan["plan_fingerprint"],
                    "created_at_utc": created_at.isoformat(timespec="seconds"),
                    "output_path": output_path.name,
                },
                indent=2,
            )
            + "\n"
        )

    # Execute retrieval without generation, then build versioned records and
    # candidate-minus-control comparisons without revising the human selection.
    execution = run_retrieval(plan, prepared_inputs, resources, rerank, reranker_config)
    run_set = build_reserved_run_set(
        execution["execution_result"],
        execution["run_contexts"],
        created_at_utc=created_at.isoformat(timespec="seconds"),
    )
    comparison = compare_reserved_run_set(run_set)

    if usage_path.read_bytes() != usage_before:
        raise RuntimeError("Reserved retrieval unexpectedly changed API usage.")

    # Bundle the approved plan, full results and comparison in one auditable file.
    evaluation = {
        "schema_version": "reserved-retrieval-evaluation.v1",
        "plan": plan,
        "run_set": run_set,
        "comparison": comparison,
    }

    # Serialize before opening the output: invalid numeric values (NaN/Infinity)
    # must fail without leaving an empty result file. Mode "x" forbids overwriting.
    serialized = json.dumps(evaluation, ensure_ascii=False, indent=2, allow_nan=False)
    with output_path.open("x", encoding="utf-8") as stream:
        stream.write(serialized + "\n")

    # Print a compact summary; the JSON retains the full per-question evidence.
    for row in comparison["rows"]:
        print(
            f"{row['run_id']}: {row['metrics']}; total_ms={row['timings_ms']['total']:.3f}"
        )

    print(f"Result: {output_path.relative_to(ROOT)}")
    print(f"Run-set fingerprint: {run_set['run_set_fingerprint']}")
    print("API requests: 0; usage ledger unchanged. Development selection unchanged.")


if __name__ == "__main__":
    main()
