"""Measure Locator ranking matches in a previously recorded retrieval run."""

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from knowledge_copilot.evaluation.metrics import (
    aggregate_retrieval,
    expected_locator_ranks,
    retrieval_metrics,
)
from knowledge_copilot.evaluation.seed import load_seed

ROOT = Path(__file__).resolve().parents[1]
# Compare the four retrieval routes recorded for each strategy (A and B).
METHODS = ("bm25", "vector", "rrf", "reranked")


def file_hash(path: Path) -> str:
    # Identify the exact file contents, not just its name or modification date.
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    # 1. Load the recorded run and verify that it uses the current Seed Evaluation Set.
    # This script summarizes existing rankings; it does not run retrieval again.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    args = parser.parse_args()

    run = json.loads(args.input.read_text(encoding="utf-8"))
    if run["schema_version"] != "seed-retrieval.build-10.v1":
        raise ValueError("Unexpected retrieval run schema.")

    seed_path = ROOT / "data/eval/seed-questions.yaml"
    seed = load_seed(seed_path)
    if run["seed_sha256"] != file_hash(seed_path):
        raise ValueError("Seed annotations do not match the recorded retrieval run.")

    # Index the annotations by question ID, then require one case per question
    # for each strategy. The length and set checks reject duplicates and omissions.
    questions = {item["id"]: item for item in seed["questions"]}
    expected_cases = {
        (strategy, question_id) for strategy in ("a", "b") for question_id in questions
    }
    actual_cases = [(item["strategy"], item["question_id"]) for item in run["records"]]
    if len(actual_cases) != len(expected_cases) or set(actual_cases) != expected_cases:
        raise ValueError(
            "Expected exactly one recorded case per question and strategy."
        )

    # 2. Match expected Locators against the top five hits of each ranking.
    # Keep every question here, including those excluded from the main averages.
    results = []
    for record in run["records"]:
        question = questions[record["question_id"]]
        if record["question"] != question["question"]:
            raise ValueError("Recorded question text does not match the seed.")
        for method in METHODS:
            # Each expected Locator maps to its first one-based rank, or None
            # when absent from the top five. Only Locator identity is checked;
            # matching a Locator does not verify that its text supports every fact.
            ranks = expected_locator_ranks(
                record["rankings"][method],
                question["expected_evidence"],
                k=5,
            )

            # 3. Compute per-question recall, full hit, and reciprocal rank.
            # Example: two expected Locators with ranks 2 and None give recall
            # 0.5, full_hit False, and reciprocal_rank 0.5 (1 / best found rank).
            # Questions with no expected evidence receive None for all metrics.
            results.append(
                {
                    "strategy": record["strategy"],
                    "method": method,
                    "question_id": question["id"],
                    "language": question["language"],
                    "category": question["category"],
                    "expected_locator_ranks": ranks,
                    "metrics": retrieval_metrics(ranks),
                }
            )

    # Average the per-question metrics for each strategy/route pair (eight rows).
    # aggregate_retrieval includes only answerable and multi-document categories:
    # 13 eligible questions in the current seed, with equal weight per question.
    # The other seven remain in results for separate inspection, not in these means.
    summaries = []
    print("Locator metrics only; supporting facts have not been verified.")
    print("Strategy | Method   | N  | Recall@5 | Full-hit@5 | MRR@5")
    for strategy in ("a", "b"):
        for method in METHODS:
            selected = [
                item
                for item in results
                if item["strategy"] == strategy and item["method"] == method
            ]
            overall = aggregate_retrieval(selected)
            # Apply the same eligibility rules to the English and French subsets.
            slices = {
                language: aggregate_retrieval(
                    [item for item in selected if item["language"] == language]
                )
                for language in ("en", "fr")
            }
            summaries.append(
                {
                    "strategy": strategy,
                    "method": method,
                    "overall": overall,
                    "by_language": slices,
                }
            )
            print(
                f"{strategy.upper():8} | {method:8} | {overall['question_count']:2} | "
                f"{overall['recall_at_5']:.4f}   | {overall['full_hit_rate_at_5']:.4f}     | "
                f"{overall['mrr_at_5']:.4f}"
            )

    # 4. Summarize recorded latency across all 20 questions per strategy.
    # total = retrieval; reranker = its incremental work; pipeline_total = both.
    # These measurements exclude model loading and come from a single run.
    latency = {}
    for strategy in ("a", "b"):
        cases = [item for item in run["records"] if item["strategy"] == strategy]
        latency[strategy] = {}
        for stage in ("total", "reranker", "pipeline_total"):
            values = np.asarray(
                [item["timings_ms"][stage] for item in cases], dtype=float
            )
            if not np.all(np.isfinite(values)) or np.any(values < 0):
                raise ValueError("Recorded timings must be finite and nonnegative.")
            # p50 is the median; p95 is the 95th percentile, using linear interpolation.
            p50, p95 = np.percentile(values, [50, 95], method="linear")
            latency[strategy][stage] = {
                "case_count": len(cases),
                "p50_ms": float(p50),
                "p95_ms": float(p95),
            }
        measured = latency[strategy]["reranker"]
        print(
            f"\n{strategy.upper()} reranker: p50={measured['p50_ms']:.1f} ms; p95={measured['p95_ms']:.1f} ms; N={len(cases)}"
        )

    # Package the comparison, timings, and all per-question results with their
    # interpretation and provenance hashes, so the summary can be traced later.
    summary = {
        "schema_version": "seed-locator-summary.build-10.v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "input_run": args.input.resolve().as_posix(),
        "input_run_sha256": file_hash(args.input),
        "seed_sha256": file_hash(seed_path),
        "evaluation_code_sha256": {
            relative: file_hash(ROOT / relative)
            for relative in (
                "scripts/summarize_seed_retrieval.py",
                "src/knowledge_copilot/evaluation/metrics.py",
            )
        },
        "interpretation": {
            "scope": "Locator matches, not supporting-fact or passage-level recall",
            "eligible_categories": ["answerable", "multi-document"],
            "top_k": 5,
            "recall": "Macro average of found expected Locators / expected Locators per eligible question",
            "mrr": "Macro average reciprocal rank of the first expected Locator, zero if absent from top 5",
            "full_hit": "All expected Locators occur in the top 5 Retrieval Units",
            "latency": "One recorded run, all 20 questions per strategy; linear percentiles; excludes model loading",
            "total": "BM25, vector, RRF and shared validation/filtering",
            "reranker": "Incremental window preparation, scoring and candidate sorting",
            "pipeline_total": "Retrieval plus reranking",
        },
        "summaries": summaries,
        "latency": latency,
        "per_question": results,
    }

    # Write a separate JSON next to the input run. Exclusive creation ("x")
    # prevents overwriting an existing summary or modifying the original results.
    output = args.input.with_name(args.input.stem + ".locator-summary.json")
    with output.open("x", encoding="utf-8") as stream:
        stream.write(
            json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        )
    print(f"\nSummary: {output}")
    print("Locator comparison completed.")


if __name__ == "__main__":
    main()
