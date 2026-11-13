"""Declare a separate exploratory fifty-question answer plan for Corpus v2."""

import json
from pathlib import Path

from run_development_evaluation import load_frozen_golden_set

from knowledge_copilot.corpus.storage import read_source_units
from knowledge_copilot.evaluation.answer_plan import build_answer_evaluation_plan
from knowledge_copilot.evaluation.answer_tasks import build_answer_tasks
from knowledge_copilot.evaluation.golden import load_golden_batch
from knowledge_copilot.evaluation.golden_set import assemble_golden_set
from knowledge_copilot.evaluation.seed import load_seed
from knowledge_copilot.generation.resources import load_answer_resources
from knowledge_copilot.retrieval.vector_manifest_v2 import (
    validate_derived_inputs_v2,
)

ROOT = Path(__file__).resolve().parents[1]


def main(*, root: Path = ROOT) -> dict:
    results = root / "data/eval/results"
    original_plan = json.loads(
        (results / "answer-evaluation-plan.v1.json").read_text(encoding="utf-8")
    )
    matches = []
    for path in sorted(results.glob("development-retrieval-selection.v1.*.json")):
        selection = json.loads(path.read_text(encoding="utf-8"))
        if selection.get("selection_fingerprint") == original_plan[
            "source_selection_fingerprint"
        ]:
            matches.append(selection)
    if len(matches) != 1:
        raise ValueError("Expected one approved selection matching the v1 plan")

    golden_set, freeze_manifest = load_frozen_golden_set(root)
    if (
        build_answer_evaluation_plan(matches[0], golden_set, freeze_manifest)
        != original_plan
    ):
        raise ValueError("The original answer plan no longer matches frozen inputs")

    corpus = validate_derived_inputs_v2(root)
    resources = load_answer_resources(root, "a", corpus_version="v2")
    source_records = read_source_units(root / "data/derived/source-units.v2.jsonl")
    sources = {record.unit_id: record for record in source_records}
    if len(sources) != len(source_records):
        raise ValueError("Corpus v2 contains duplicate Source Unit IDs")
    evaluation = root / "data/eval"
    annotations = [
        load_golden_batch(evaluation / name)["questions"]
        for name in (
            "seed-annotations-001-010.v1.yaml",
            "seed-annotations-011-020.v1.yaml",
            "development-questions.v1.yaml",
            "reserved-questions.v1.yaml",
        )
    ]
    assembled_v2 = assemble_golden_set(
        load_seed(evaluation / "seed-questions.yaml")["questions"],
        annotations[0] + annotations[1],
        annotations[2],
        annotations[3],
        sources,
    )
    if assembled_v2 != golden_set:
        raise ValueError("Golden Set evidence does not remain valid on Corpus v2")
    plan = build_answer_evaluation_plan(
        matches[0],
        golden_set,
        freeze_manifest,
        corpus_version="v2",
        corpus_fingerprint=corpus["input_fingerprint"],
        vector_fingerprint=resources["input_manifest"]["input_fingerprint"],
    )
    build_answer_tasks(plan, matches[0], golden_set, freeze_manifest)

    output = results / "answer-evaluation-plan.v2.json"
    if output.exists():
        existing = json.loads(output.read_text(encoding="utf-8"))
        if existing != plan:
            raise ValueError("Existing Corpus v2 plan differs; do not overwrite it")
    else:
        with output.open("x", encoding="utf-8") as stream:
            json.dump(plan, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
    print(
        json.dumps(
            {
                "plan": output.relative_to(root).as_posix(),
                "plan_fingerprint": plan["plan_fingerprint"],
                "corpus_version": plan["corpus"]["version"],
                "evaluation_scope": plan["evaluation_scope"],
                "question_count": plan["question_count"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return plan


if __name__ == "__main__":
    main()
