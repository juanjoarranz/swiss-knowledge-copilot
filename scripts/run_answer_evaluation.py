"""Check or advance versioned answer evaluations in bounded batches."""

import argparse
import json
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from time import perf_counter

from run_development_evaluation import load_frozen_golden_set

from knowledge_copilot.evaluation.answer_batch import run_answer_batch
from knowledge_copilot.evaluation.answer_tasks import build_answer_tasks
from knowledge_copilot.generation.rerank_backend import load_rerank_operation
from knowledge_copilot.generation.resources import load_answer_resources
from knowledge_copilot.generation.runtime import answer_question
from knowledge_copilot.retrieval.embeddings import create_embedding_client

ROOT = Path(__file__).resolve().parents[1]


def main(argv: list[str] | None = None, *, root: Path = ROOT) -> int:
    """Validate inputs and optionally execute a bounded answer batch.

    Args:
            argv: Command-line arguments, or ``None`` to use ``sys.argv``.
            root: Project root containing versioned plans, selections and dataset.

    Returns:
            One if the printed batch status is ``blocked`` or
            ``complete_with_failures``, otherwise zero.
            Without arguments, only inputs
            and existing attempts are checked; no models are loaded or APIs called.

    Raises:
            SystemExit: Arguments are invalid or help is requested. Execution
                    requires ``--execute --max-new-attempts N`` with a positive integer.
            ValueError: The plan has no unique matching selection, frozen inputs
                    differ from the plan, or existing attempt artifacts are invalid.
            RuntimeError: A previous attempt requires review before continuing.
            OSError: Inputs or attempt artifacts cannot be read or persisted.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Execute new answers instead of only checking the frozen evaluation.",
    )
    parser.add_argument(
        "--corpus-version",
        choices=("v1", "v2"),
        default="v2",
        help="Use the frozen v1 run or the separate exploratory v2 run.",
    )
    parser.add_argument(
        "--max-new-attempts",
        type=int,
        help="Positive limit on new question attempts; requires --execute.",
    )
    parser.add_argument(
        "--acknowledge-recorded-failures",
        action="store_true",
        help=(
            "Allow continuation past verified recorded failures; "
            "never repeat or correct recorded attempts."
        ),
    )
    args = parser.parse_args(argv)

    # Require both execution flags so a check cannot accidentally become paid work.
    if args.execute:
        if args.max_new_attempts is None or args.max_new_attempts <= 0:
            parser.error("--execute requires --max-new-attempts N with N > 0")
    elif args.max_new_attempts is not None:
        parser.error("--max-new-attempts requires --execute")

    results_dir = root / "data/eval/results"
    corpus_version = args.corpus_version
    plan = json.loads(
        (results_dir / f"answer-evaluation-plan.{corpus_version}.json").read_text(
            encoding="utf-8"
        )
    )
    if not isinstance(plan, dict) or not plan.get("source_selection_fingerprint"):
        raise ValueError("Answer evaluation plan must identify its source selection.")

    # Match the frozen decision, not the newest filename: later selections may differ.
    matching_selections = []
    for selection_path in sorted(
        results_dir.glob("development-retrieval-selection.v1.*.json")
    ):
        selection = json.loads(selection_path.read_text(encoding="utf-8"))
        if (
            isinstance(selection, dict)
            and selection.get("selection_fingerprint")
            == plan["source_selection_fingerprint"]
        ):
            matching_selections.append(selection)

    if len(matching_selections) != 1:
        raise ValueError(
            "Answer evaluation plan requires exactly one matching selection."
        )

    # Reconstructing the plan verifies all fifty annotations and their frozen order.
    golden_set, freeze_manifest = load_frozen_golden_set(root)
    tasks = build_answer_tasks(
        plan, matching_selections[0], golden_set, freeze_manifest
    )

    if corpus_version == "v2":
        from knowledge_copilot.retrieval.vector_manifest_v2 import (
            validate_derived_inputs_v2,
        )

        manifest = validate_derived_inputs_v2(root)
        if plan["corpus"]["input_fingerprint"] != manifest["input_fingerprint"]:
            raise ValueError("Corpus v2 fingerprint differs from the answer plan")
        resources = load_answer_resources(
            root, plan["retrieval"]["strategy"], corpus_version="v2"
        )
        if (
            plan["corpus"]["vector_input_fingerprint"]
            != resources["input_manifest"]["input_fingerprint"]
        ):
            raise ValueError("Corpus v2 vector fingerprint differs from the plan")

    # partial stores factories without invoking them, keeping check mode API-free.
    answer_options = {
        "root": root,
        "client_factory": create_embedding_client,
        "rerank_factory": load_rerank_operation,
        "final_evaluation": True,
    }
    if corpus_version == "v2":
        answer_options["corpus_version"] = "v2"
    answer = partial(answer_question, **answer_options)

    # Acknowledgement applies in both modes and never authorizes replaying a failure.
    # Stable paths let the runner resume the unrecorded suffix across bounded batches.
    progress = run_answer_batch(
        tasks,
        plan,
        output_dir=results_dir / f"answer-evaluation.{corpus_version}",
        usage_path=results_dir / "api-usage.v1.jsonl",
        answer=answer,
        clock=perf_counter,
        claimed_at_utc=datetime.now(UTC).isoformat(timespec="seconds"),
        max_new_attempts=args.max_new_attempts if args.execute else 0,
        allow_recorded_failures=args.acknowledge_recorded_failures,
    )

    print(json.dumps(progress, indent=2, ensure_ascii=False, allow_nan=False))

    return 1 if progress["status"] in ("blocked", "complete_with_failures") else 0


if __name__ == "__main__":
    raise SystemExit(main())
