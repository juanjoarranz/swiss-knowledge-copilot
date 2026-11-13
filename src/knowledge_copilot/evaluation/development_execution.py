"""Execute the matched development matrix against loaded retrieval resources."""

from copy import deepcopy
from time import perf_counter

from knowledge_copilot.evaluation.development_matrix_runner import (
    run_development_experiment_matrix,
)
from knowledge_copilot.evaluation.retrieval_batch import evaluate_retrieval_batch
from knowledge_copilot.evaluation.retrieval_question import evaluate_retrieval_question
from knowledge_copilot.generation.retrieval import retrieve_answer_candidates
from knowledge_copilot.retrieval.fragmentation import RetrievalUnit
from knowledge_copilot.utils.fingerprint import canonical_sha256


def execute_development_retrieval_matrix(
    matrix: dict,
    prepared_inputs: dict,
    resources_by_strategy: dict,
    *,
    rerank,
    reranker_config: dict,
    retrieve=None,
    clock=None,
) -> dict:
    """Execute matched retrieval experiments using already loaded resources.

    Args:
        matrix: Development matrix with ordered experiments and shared settings.
        prepared_inputs: Prepared questions, cached query vectors and cache keys.
        resources_by_strategy: Exactly the ``a`` and ``b`` resource dictionaries,
            each providing rows, keyword/vector indexes and an input manifest.
        rerank: Loaded callable used only by reranked experiments.
        reranker_config: Configuration identifying the loaded reranker.
        retrieve: Optional retrieval callable; defaults to real answer retrieval.
        clock: Optional clock in seconds; defaults to ``perf_counter``.

    Returns:
        The ordered ``matrix_result`` and ``run_contexts`` keyed by experiment id,
        containing input fingerprints and total batch timings in milliseconds.

    Raises:
        ValueError: If dependencies are not callable, resources or reranker
            configuration are invalid, or the runner rejects development inputs.

    Notes:
        No files, models or clients are loaded here. Retrieval and evaluation
        failures propagate immediately rather than returning partial results.
    """
    # Resolve injectable operations and validate both strategies before retrieval.
    retrieve_operation = (
        retrieve if retrieve is not None else retrieve_answer_candidates
    )
    clock_operation = clock if clock is not None else perf_counter
    if not callable(retrieve_operation):
        raise ValueError("retrieve must be callable.")  # noqa: TRY004
    if not callable(clock_operation):
        raise ValueError("clock must be callable.")  # noqa: TRY004
    if not isinstance(resources_by_strategy, dict) or set(resources_by_strategy) != {
        "a",
        "b",
    }:
        raise ValueError("resources_by_strategy must contain exactly 'a' and 'b'.")
    if not callable(rerank):
        raise ValueError("rerank must be callable.")  # noqa: TRY004
    if not isinstance(reranker_config, dict):
        raise ValueError("reranker_config must be a dictionary.")  # noqa: TRY004
    required_resource_fields = {
        "rows",
        "keyword_index",
        "vector_index",
        "input_manifest",
    }
    for strategy, resources in resources_by_strategy.items():
        if not isinstance(resources, dict) or not required_resource_fields.issubset(
            resources
        ):
            raise ValueError(
                f"Resources for strategy '{strategy}' must provide rows, "
                "keyword_index, vector_index and input_manifest."
            )

    # Cache keys identify model, dimensions and text without hashing full vectors.
    query_cache_fingerprint = canonical_sha256(
        prepared_inputs["query_embedding_cache_keys"]
    )
    run_contexts = {}

    def execute_experiment(*, experiment, settings, questions, query_vectors):
        strategy = experiment["strategy"]
        retrieval_path = experiment["retrieval_path"]
        resources = resources_by_strategy[strategy]
        started = clock_operation()

        def retrieve_question(question):
            # BM25 needs no vector; only the reranked path receives the reranker.
            query_embedding = (
                None if retrieval_path == "bm25" else query_vectors[question["id"]]
            )
            rerank_operation = rerank if retrieval_path == "reranked" else None
            retrieved = retrieve_operation(
                question["question"],
                resources["rows"],
                retrieval_path=retrieval_path,
                branch_k=settings["branch_k"],
                rrf_rank_constant=settings["rrf_rank_constant"],
                keyword_index=resources["keyword_index"],
                vector_index=resources["vector_index"],
                query_embedding=query_embedding,
                rerank=rerank_operation,
                # Unfiltered evaluation searches the entire EN/FR Corpus.
                doc_id=None,
                source_language=None,
                publisher=None,
            )

            # Evaluate domain fields, retaining raw scores and windows separately.
            units = [
                RetrievalUnit(
                    retrieval_id=candidate["retrieval_id"],
                    source_unit_id=candidate["source_unit_id"],
                    locator=candidate["locator"],
                    doc_id=candidate["doc_id"],
                    language=candidate["language"],
                    text=candidate["text"],
                    char_start=candidate["char_start"],
                    char_end=candidate["char_end"],
                )
                for candidate in retrieved["candidates"]
            ]
            evaluation = evaluate_retrieval_question(
                question, units, k=settings["metric_top_k"]
            )
            return {
                **evaluation,
                "eligible_count": retrieved["eligible_count"],
                "retrieved_candidates": deepcopy(retrieved["candidates"]),
            }

        # Time the complete batch, excluding fingerprint bookkeeping.
        batch_report = evaluate_retrieval_batch(questions, retrieve_question)
        total_ms = (clock_operation() - started) * 1000
        input_fingerprints = {
            "retrieval_inputs": canonical_sha256(resources["input_manifest"]),
            "query_embedding_cache_keys": query_cache_fingerprint,
        }
        if retrieval_path == "reranked":
            input_fingerprints["reranker_config"] = canonical_sha256(reranker_config)
        run_contexts[experiment["experiment_id"]] = {
            "input_fingerprints": input_fingerprints,
            "timings_ms": {"total": total_ms},
        }
        return batch_report

    # Delegate input validation, ordering and per-experiment copies to the runner.
    matrix_result = run_development_experiment_matrix(
        matrix, prepared_inputs, execute_experiment
    )
    return {"matrix_result": matrix_result, "run_contexts": run_contexts}
