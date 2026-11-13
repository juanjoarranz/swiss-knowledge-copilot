from copy import deepcopy

from knowledge_copilot.evaluation.answer_plan import build_answer_evaluation_plan


def build_answer_tasks(
    plan: dict,
    selection: dict,
    golden_set: dict,
    freeze_manifest: dict,
) -> list[dict]:
    """Build independent question tasks only for the matching frozen plan.

    Args:
        plan: Previously declared fifty-question answer evaluation plan.
        selection: Approved development-only retrieval selection.
        golden_set: Frozen dataset containing the complete question annotations.
        freeze_manifest: Freeze metadata used to reconstruct the plan.

    Returns:
        Thirty development tasks followed by twenty reserved tasks in declared
        order, each containing only ``split`` and a deep-copied ``question``.
        Inputs are not modified and no answers are generated or APIs called.

    Raises:
        ValueError: The reconstructed plan differs from ``plan``, or its inputs
            fail the answer evaluation plan validation.
    """
    version = plan.get("schema_version")
    if version == "answer-evaluation-plan.v1":
        reconstructed_plan = build_answer_evaluation_plan(
            selection, golden_set, freeze_manifest
        )
    elif version == "answer-evaluation-plan.v2":
        corpus = plan.get("corpus")
        if not isinstance(corpus, dict) or corpus.get("version") != "v2":
            raise ValueError("Answer evaluation v2 plan has no Corpus v2 binding.")
        reconstructed_plan = build_answer_evaluation_plan(
            selection,
            golden_set,
            freeze_manifest,
            corpus_version="v2",
            corpus_fingerprint=corpus.get("input_fingerprint"),
            vector_fingerprint=corpus.get("vector_input_fingerprint"),
        )
    else:
        raise ValueError("Unsupported answer evaluation plan version.")
    if reconstructed_plan != plan:
        raise ValueError("Answer evaluation plan does not match the frozen inputs.")

    return [
        {"split": split, "question": deepcopy(question)}
        for split in ("development", "reserved")
        for question in golden_set[split]
    ]
