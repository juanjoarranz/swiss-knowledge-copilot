import json
from pathlib import Path

from knowledge_copilot.generation.pipeline import answer_from_candidates
from knowledge_copilot.generation.resources import load_answer_resources
from knowledge_copilot.generation.retrieval import retrieve_answer_candidates
from knowledge_copilot.generation.tracing import trace_stage
from knowledge_copilot.retrieval.embeddings import embed_texts
from knowledge_copilot.utils.validations import (
    validate_int_notboolean,
    validate_int_notboolean_positive,
    validate_nonempty_string,
)


def answer_question(
    question,
    *,
    root,
    corpus_root: Path | None = None,
    client_factory,
    language,
    strategy,
    retrieval_path,
    doc_id=None,
    source_language=None,
    publisher=None,
    max_input_tokens=None,
    max_output_tokens=2048,
    rerank_factory=None,
    final_evaluation=False,
    corpus_version="v1",
    cache_query_embeddings: bool = True,
    cache_generation_prompt: bool = True,
) -> dict:
    """Answer a question end to end, from validation to a metadata-rich result.

    Validates the arguments, loads the resources selected by ``strategy``,
    retrieves ranked candidates along ``retrieval_path``, and generates a
    validated, auditable answer. It orchestrates the whole flow: argument
    checks run before any resource loading, the provider client is always
    opened through a context manager (``with``), and the returned dictionary
    bundles the answer with the retrieval metadata needed for auditing.

    Args:
        question: Non-empty question string.
        root: Runtime root used to locate configuration and the API usage ledger.
        corpus_root: Root of the frozen Corpus and its provenance files. Defaults
            to the runtime root for historical callers.
        client_factory: Callable returning a context manager that yields the
            provider client; it receives the ``.env`` path when one exists.
        language: Answer language, either "en" or "fr".
        strategy: Corpus strategy whose resources to load, "a" or "b".
        retrieval_path: Route to run: "bm25", "vector", "rrf", or
            "reranked".
        doc_id: Required document ID filter, or None to skip this filter.
        source_language: Required language filter, or None to skip this
            filter.
        publisher: Required publisher filter, or None to skip this filter.
        max_input_tokens: Maximum number of tokens allowed for the generation
            input, or None to let the pipeline decide from the provider
            defaults.
        max_output_tokens: Maximum number of generation output tokens.
        rerank_factory: Callable building the reranker from its config.
            Required when ``retrieval_path`` is "reranked".
        corpus_version: ``v1`` for frozen historical resources or ``v2`` for
            the repaired, separately indexed Corpus.
        cache_query_embeddings: When True (the default), the query embedding
            is cached on disk under ``data/derived/embedding-cache.v1`` to
            avoid recomputing it across runs. Set it to False to bypass the
            cache. Has no effect for the "bm25" retrieval path, which does
            not use embeddings.
        cache_generation_prompt: When True (the default), preserves default
            prompt caching behavior on generation requests. Set it to False to
            disable implicit prompt caching.

    Returns:
        A dictionary with the validated answer and its cited passages,
        extended with a ``retrieval`` block carrying the strategy, path,
        applied filters, ``eligible_count``, the input manifest fingerprint,
        and the reranker config when reranking ran.

    Raises:
        ValueError: If any argument is invalid (question, language, strategy,
            retrieval_path, max_output_tokens, client_factory, or the missing
            rerank_factory for "reranked"). Errors from resource loading,
            embedding, retrieval, or generation propagate unchanged.
    """

    # 1. Validate the arguments before loading resources.
    validate_nonempty_string(question, "question must be a non-empty string")

    if language not in ("en", "fr"):
        raise ValueError(f"language must be 'en' or 'fr', got {language!r}")

    if strategy not in ("a", "b"):
        raise ValueError(f"strategy must be 'a' or 'b', got {strategy!r}")
    if corpus_version not in ("v1", "v2"):
        raise ValueError(f"corpus_version must be 'v1' or 'v2', got {corpus_version!r}")

    if retrieval_path not in ("bm25", "vector", "rrf", "reranked"):
        raise ValueError(
            f"retrieval_path must be one of 'bm25', 'vector', 'rrf', 'reranked'; got {retrieval_path!r}"
        )
    if max_input_tokens is not None:
        validate_int_notboolean_positive(
            max_input_tokens,
            "max_input_tokens must be a positive integer, not a boolean",
        )

    validate_int_notboolean(
        max_output_tokens, "max_output_tokens must be an integer, not a boolean"
    )
    if not 1 <= max_output_tokens <= 128_000:
        raise ValueError(
            f"max_output_tokens must be an integer between 1 and 128,000, got {max_output_tokens!r}"
        )

    if not callable(client_factory):
        raise ValueError(  # noqa: TRY004
            f"client_factory must be callable, got {client_factory!r}"
        )

    if retrieval_path == "reranked" and not callable(rerank_factory):
        raise ValueError(
            f"rerank_factory must be callable when retrieval_path is 'reranked', got {rerank_factory!r}"
        )

    # 2. Load the resources.
    resources_root = root if corpus_root is None else corpus_root
    if corpus_version == "v1":
        answer_resources = load_answer_resources(resources_root, strategy)
    else:
        answer_resources = load_answer_resources(
            resources_root, strategy, corpus_version=corpus_version
        )

    # 3. Prepare the reranker only for "reranked".
    if retrieval_path == "reranked":
        reranker_config = json.loads(
            (root / "configs/reranker.v1.json").read_text(encoding="utf-8")
        )
        rerank_candidates = rerank_factory(
            reranker_config
        )  # -> rerank_factory is a callable function received as parameter
    else:
        reranker_config = None
        rerank_candidates = None

    # 4. Open the client using `with`.
    env_path = (root / ".env") if (root / ".env").exists() else None
    with client_factory(env_path) as client:
        # 5. Get the query embedding depending on the route.
        if retrieval_path == "bm25":
            query_embedding = None
        else:
            with trace_stage("embedding"):
                query_embedding = embed_texts(
                    client,
                    texts=[question],
                    cache_dir=(
                        root / "data/derived/embedding-cache.v1"
                        if cache_query_embeddings
                        else None
                    ),
                    usage_path=root / "data/eval/results/api-usage.v1.jsonl",
                    dimensions=answer_resources["embedding_dimensions"],
                )[0]

        # 6. Retrieve the candidates.
        answer_candidates = retrieve_answer_candidates(
            question=question,
            rows=answer_resources["rows"],
            retrieval_path=retrieval_path,
            keyword_index=answer_resources["keyword_index"],
            vector_index=answer_resources["vector_index"],
            query_embedding=query_embedding,
            rerank=rerank_candidates,
            doc_id=doc_id,
            source_language=source_language,
            publisher=publisher,
        )

        # 7. Generate the answer.
        answer = answer_from_candidates(
            question=question,
            candidates=answer_candidates["candidates"],
            sources_by_id=answer_resources["sources_by_id"],
            client=client,
            usage_path=root / "data/eval/results/api-usage.v1.jsonl",
            language=language,
            max_input_tokens=max_input_tokens,
            max_output_tokens=max_output_tokens,
            final_evaluation=final_evaluation,
            cache_generation_prompt=cache_generation_prompt,
        )

        # 8. Add metadata to the result and return it.
        return {
            **answer,
            "retrieval": {
                **(
                    {"corpus_version": corpus_version} if corpus_version == "v2" else {}
                ),
                "strategy": strategy,
                "path": retrieval_path,
                "filters": {
                    "doc_id": doc_id,
                    "source_language": source_language,
                    "publisher": publisher,
                },
                "eligible_count": answer_candidates["eligible_count"],
                "input_fingerprint": answer_resources["input_manifest"][
                    "input_fingerprint"
                ],
                "reranker_config": reranker_config,
            },
        }
