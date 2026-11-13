"""Orchestrate the complete development retrieval evaluation workflow."""

from pathlib import Path

from knowledge_copilot.evaluation.development_comparison import (
    compare_development_run_set,
)
from knowledge_copilot.evaluation.development_execution import (
    execute_development_retrieval_matrix,
)
from knowledge_copilot.evaluation.development_run_set import build_development_run_set
from knowledge_copilot.evaluation.experiment_matrix import (
    build_development_experiment_matrix,
)
from knowledge_copilot.generation.rerank_backend import load_rerank_operation
from knowledge_copilot.generation.resources import load_answer_resources

EXPECTED_DEVELOPMENT_QUESTION_IDS = (
    *(f"seed-{index:03d}" for index in range(1, 21)),
    *(f"dev-{index:03d}" for index in range(1, 11)),
)


def _validate_prepared_inputs(prepared_inputs: dict) -> None:
    """Reject incomplete or non-development inputs before expensive loading."""
    if not isinstance(prepared_inputs, dict):
        raise ValueError("prepared_inputs must be a dictionary.")  # noqa: TRY004

    if prepared_inputs.get("split") != "development":
        raise ValueError(
            "Development evaluation requires prepared_inputs['split'] to be "
            f"'development', got {prepared_inputs.get('split')!r}."
        )

    questions = prepared_inputs.get("questions")
    if not isinstance(questions, list):
        raise ValueError(  # noqa: TRY004
            "prepared_inputs['questions'] must be a list."
        )
    question_ids = tuple(
        question.get("id") if isinstance(question, dict) else None
        for question in questions
    )
    if question_ids != EXPECTED_DEVELOPMENT_QUESTION_IDS:
        raise ValueError(
            "Development evaluation requires the frozen question ids in order: "
            f"expected {list(EXPECTED_DEVELOPMENT_QUESTION_IDS)}, "
            f"got {list(question_ids)}."
        )

    if prepared_inputs.get("question_count") != len(
        EXPECTED_DEVELOPMENT_QUESTION_IDS
    ):
        raise ValueError(
            "prepared_inputs['question_count'] must be 30 for development "
            f"evaluation, got {prepared_inputs.get('question_count')!r}."
        )

    missing_question_ids = prepared_inputs.get("missing_question_ids")
    if not isinstance(missing_question_ids, list):
        raise ValueError(  # noqa: TRY004
            "prepared_inputs['missing_question_ids'] must be a list."
        )
    if missing_question_ids:
        raise ValueError(
            "Missing query embeddings for question ids: "
            f"{missing_question_ids}."
        )

    expected_ids = set(EXPECTED_DEVELOPMENT_QUESTION_IDS)
    for field in ("query_vectors", "query_embedding_cache_keys"):
        values = prepared_inputs.get(field)
        if not isinstance(values, dict):
            raise ValueError(  # noqa: TRY004
                f"prepared_inputs[{field!r}] must be a dictionary."
            )
        actual_ids = set(values)
        if actual_ids != expected_ids:
            missing_ids = sorted(expected_ids - actual_ids)
            unexpected_ids = sorted(actual_ids - expected_ids)
            raise ValueError(
                f"prepared_inputs[{field!r}] must cover exactly the frozen "
                f"development question ids. Missing ids: {missing_ids}. "
                f"Unexpected ids: {unexpected_ids}."
            )

    if prepared_inputs.get("cached_question_count") != len(expected_ids):
        raise ValueError(
            "prepared_inputs['cached_question_count'] must be 30 for development "
            f"evaluation, got {prepared_inputs.get('cached_question_count')!r}."
        )


def run_development_retrieval_evaluation(
    root: Path,
    prepared_inputs: dict,
    *,
    reranker_config: dict,
    created_at_utc: str,
    load_resources=load_answer_resources,
    load_reranker=load_rerank_operation,
    retrieve=None,
    clock=None,
) -> dict:
    """Return the reproducible run set and comparison for development retrieval.

    Args:
        root: Project root used to load the retrieval resources.
        prepared_inputs: Thirty development questions and cached query vectors.
        reranker_config: Configuration identifying the reranker to load.
        created_at_utc: ISO-8601 UTC timestamp stamped on every run record.
        load_resources: Resource loader called once for each strategy.
        load_reranker: Reranker loader called once with ``reranker_config``.
        retrieve: Optional retrieval callable forwarded to matrix execution.
        clock: Optional clock in seconds forwarded to matrix execution.

    Returns:
        A ``development-retrieval-evaluation.v1`` dictionary containing the
        reproducible ``run_set`` and its controlled ``comparison``.

    Raises:
        ValueError: If the prepared inputs are not the exact frozen development
            split, or if their vectors and cache keys are incomplete or contain
            unexpected question ids.

    Notes:
        Component failures propagate unchanged. This workflow does not select
        a configuration, access reserved questions or write output files.
    """
    # Reject malformed or incomplete inputs before building or loading anything.
    _validate_prepared_inputs(prepared_inputs)

    # Fix the default settings for all eight matched experiments.
    matrix = build_development_experiment_matrix()

    # Reuse both strategies' resources and a single reranker across the matrix.
    resources_by_strategy = {
        strategy: load_resources(root, strategy) for strategy in ("a", "b")
    }
    rerank = load_reranker(reranker_config)

    # Delegate retrieval, metrics and timing for all 8 x 30 evaluations.
    execution = execute_development_retrieval_matrix(
        matrix,
        prepared_inputs,
        resources_by_strategy,
        rerank=rerank,
        reranker_config=reranker_config,
        retrieve=retrieve,
        clock=clock,
    )

    # Preserve execution provenance before deriving controlled comparisons.
    run_set = build_development_run_set(
        execution["matrix_result"],
        execution["run_contexts"],
        created_at_utc=created_at_utc,
    )
    comparison = compare_development_run_set(run_set)

    return {
        "schema_version": "development-retrieval-evaluation.v1",
        "run_set": run_set,
        "comparison": comparison,
    }
