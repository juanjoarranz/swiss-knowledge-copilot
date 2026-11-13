"""Run and record the real matched development retrieval evaluation once."""

import json
from datetime import UTC, datetime
from pathlib import Path

from audit_golden_set import MANIFEST_PATH, audit_golden_set, check_freeze

from knowledge_copilot.corpus.storage import read_source_units
from knowledge_copilot.evaluation.development_inputs import (
    prepare_development_inputs,
)
from knowledge_copilot.evaluation.development_workflow import (
    run_development_retrieval_evaluation,
)
from knowledge_copilot.evaluation.golden import load_golden_batch
from knowledge_copilot.evaluation.golden_set import assemble_golden_set
from knowledge_copilot.evaluation.seed import load_seed

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = "data/eval/results"


def load_frozen_golden_set(root: Path) -> tuple[dict, dict]:
    """Return the assembled Golden Set after verifying its frozen audit."""
    freeze_path = root / MANIFEST_PATH
    audit = audit_golden_set(root)
    check_freeze(audit, freeze_path)
    freeze_manifest = json.loads(freeze_path.read_text(encoding="utf-8"))

    source_records = read_source_units(
        root / "data/derived/source-units.v1.jsonl"
    )
    sources_by_id = {source.unit_id: source for source in source_records}
    if len(sources_by_id) != len(source_records):
        raise ValueError("Frozen Source Units contain duplicate identifiers.")

    seed_questions = load_seed(
        root / "data/eval/seed-questions.yaml"
    )["questions"]
    seed_annotations = [
        *load_golden_batch(
            root / "data/eval/seed-annotations-001-010.v1.yaml"
        )["questions"],
        *load_golden_batch(
            root / "data/eval/seed-annotations-011-020.v1.yaml"
        )["questions"],
    ]
    development_questions = load_golden_batch(
        root / "data/eval/development-questions.v1.yaml"
    )["questions"]
    reserved_questions = load_golden_batch(
        root / "data/eval/reserved-questions.v1.yaml"
    )["questions"]
    golden_set = assemble_golden_set(
        seed_questions,
        seed_annotations,
        development_questions,
        reserved_questions,
        sources_by_id,
    )
    if audit["assembled_sha256"] != freeze_manifest["audit"]["assembled_sha256"]:
        raise ValueError("Assembled Golden Set fingerprint does not match its freeze.")
    return golden_set, freeze_manifest


def format_metric(value: float) -> str:
    """Return a compact fixed-width representation of one retrieval metric."""
    return f"{value:.6f}"


def print_comparison(comparison: dict) -> None:
    """Print the eight real development rows without choosing a winner."""
    print("\nDevelopment retrieval comparison")
    print(
        "experiment_id                 locator    fact       full_hit   mrr        "
        "total_ms"
    )
    for row in comparison["rows"]:
        metrics = row["metrics"]
        print(
            f"{row['experiment_id']:<29} "
            f"{format_metric(metrics['locator_recall']):<10} "
            f"{format_metric(metrics['fact_recall']):<10} "
            f"{format_metric(metrics['fact_full_hit_rate']):<10} "
            f"{format_metric(metrics['locator_mrr']):<10} "
            f"{row['timings_ms']['total']:.3f}"
        )


def main() -> None:
    """Verify frozen inputs, run the real matrix and write one result artifact."""
    golden_set, freeze_manifest = load_frozen_golden_set(ROOT)
    vector_config = json.loads(
        (ROOT / "configs/vector-index.v1.json").read_text(encoding="utf-8")
    )
    embedding = vector_config["embedding"]
    prepared_inputs = prepare_development_inputs(
        golden_set,
        freeze_manifest,
        embedding_model=embedding["model"],
        dimensions=embedding["dimensions"],
        cache_dir=ROOT / "data/derived/embedding-cache.v1",
    )
    if prepared_inputs["missing_question_ids"]:
        raise ValueError(
            "Development query embeddings are incomplete: "
            f"{prepared_inputs['missing_question_ids']}."
        )

    reranker_config = json.loads(
        (ROOT / "configs/reranker.v1.json").read_text(encoding="utf-8")
    )
    usage_path = ROOT / "data/eval/results/api-usage.v1.jsonl"
    usage_before = usage_path.read_bytes()
    created_at = datetime.now(UTC)
    evaluation = run_development_retrieval_evaluation(
        ROOT,
        prepared_inputs,
        reranker_config=reranker_config,
        created_at_utc=created_at.isoformat(timespec="seconds"),
    )
    if usage_path.read_bytes() != usage_before:
        raise RuntimeError("Development retrieval unexpectedly changed API usage.")

    output_path = (
        ROOT
        / RESULTS_DIR
        / (
            "development-retrieval-evaluation.v1."
            f"{created_at.strftime('%Y%m%dT%H%M%S%fZ')}.json"
        )
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("x", encoding="utf-8") as stream:
        stream.write(
            json.dumps(
                evaluation,
                ensure_ascii=False,
                indent=2,
                allow_nan=False,
            )
            + "\n"
        )

    print_comparison(evaluation["comparison"])
    print(f"\nResult: {output_path.relative_to(ROOT)}")
    print(f"Run-set fingerprint: {evaluation['run_set']['run_set_fingerprint']}")
    print("API requests: 0; usage ledger unchanged.")
    print("No retrieval configuration was selected automatically.")


if __name__ == "__main__":
    main()
