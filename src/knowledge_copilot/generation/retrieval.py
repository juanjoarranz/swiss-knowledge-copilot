from knowledge_copilot.generation.tracing import trace_stage
from knowledge_copilot.retrieval.filters import select_eligible_rows
from knowledge_copilot.retrieval.hybrid import retrieve_candidates
from knowledge_copilot.retrieval.keyword import search_bm25
from knowledge_copilot.retrieval.vector_index import search_vector_index
from knowledge_copilot.utils.validations import (
    validate_int_notboolean_positive,
)


def retrieve_answer_candidates(
    question,
    rows,
    *,
    retrieval_path,
    branch_k=20,
    rrf_rank_constant=60,
    keyword_index=None,
    vector_index=None,
    query_embedding=None,
    rerank=None,
    doc_id=None,
    source_language=None,
    publisher=None,
) -> dict:
    """Return ranked, filter-aware candidate rows ready to be answered from.

    Adapts the local retrieval branches to the generation pipeline: it applies
    the metadata filters once, runs the requested route, and re-attaches each
    scored row by its retrieval ID. The route is chosen by ``retrieval_path``:
    ``bm25`` searches the keyword index only, ``vector`` searches the index only,
    ``rrf`` returns the reciprocal rank fusion of both branches, and ``reranked``
    hands the fused hits to an injected reranker and returns its ranking.
    Retrieval is retrieval-only: no language model call, no embedding request,
    and no abstention decision. Original rows are never mutated.

    Args:
        question: Question text, passed unchanged to the keyword search and
            to the reranker.
        rows: Retrieval-unit records, each with a unique ``retrieval_id``, and
            ordered to match the vectors in ``vector_index``.
        retrieval_path: Route to run: "bm25", "vector", "rrf", or "reranked".
        branch_k: Maximum number of hits returned by each retrieval branch
            ("bm25" and "vector"). Must be a positive integer; defaults to 20.
        rrf_rank_constant: Rank constant used by the reciprocal rank fusion.
            Must be a positive integer; defaults to 60.
        keyword_index: BM25 index containing exactly the retrieval IDs in
            ``rows``. Required by "bm25", "rrf", and "reranked".
        vector_index: FAISS inner-product index with one vector per row.
            Required by "vector", "rrf", and "reranked".
        query_embedding: Query vector compatible with ``vector_index``.
            Required by "vector", "rrf", and "reranked".
        rerank: Callable invoked as ``rerank(question, rows, fused_hits)`` and
            returning the final ranked candidates. Required by "reranked" and
            not called by any other route.
        doc_id: Required document ID filter, or None to skip this filter.
        source_language: Required language filter, or None to skip this filter.
        publisher: Required publisher filter, or None to skip this filter.

    Returns:
        A dictionary with ``candidates`` (ordered copies of the selected rows,
        each carrying its route ``score``, and for "reranked" any extra metadata
        the reranker added, such as ``rrf_score`` and ``best_window``) and
        ``eligible_count`` (number of rows passing the filters). Search results
        are capped at twenty per branch; the fused list is not truncated. A
        filter matching no row returns empty candidates with a zero count, and
        reranking is then skipped. Negative vector similarities are kept as
        scores; they are not an abstention threshold.

    Raises:
        ValueError: If ``retrieval_path`` is unknown, or a resource required by
            the requested route is missing. Errors raised by the underlying
            retrieval or by the reranker propagate unchanged, never falling
            back to another route.
    """

    if retrieval_path not in ("bm25", "vector", "rrf", "reranked"):
        raise ValueError(
            f"retrieval_path must be one of 'bm25', 'vector', 'rrf', 'reranked'; got {retrieval_path!r}"
        )

    if retrieval_path in ("bm25", "rrf", "reranked") and keyword_index is None:
        raise ValueError("keyword_index is required")
    if retrieval_path in ("vector", "rrf", "reranked") and vector_index is None:
        raise ValueError("vector_index is required")
    if retrieval_path in ("vector", "rrf", "reranked") and query_embedding is None:
        raise ValueError("query_embedding is required")

    validate_int_notboolean_positive(branch_k, "branch_k must be a positive integer")
    validate_int_notboolean_positive(
        rrf_rank_constant, "rrf_rank_constant must be a positive integer"
    )

    eligible_rows_positions = select_eligible_rows(
        rows, doc_id=doc_id, language=source_language, publisher=publisher
    )

    if retrieval_path == "bm25":
        eligible_retrieval_ids = {
            rows[position]["retrieval_id"] for position in eligible_rows_positions
        }
        bm25_result = search_bm25(
            keyword_index,
            query=question,
            eligible_ids=eligible_retrieval_ids,
            k=branch_k,
        )

        bm25_candidates = []
        for retrieval_id, score in bm25_result:
            row = next(row for row in rows if row["retrieval_id"] == retrieval_id)

            bm25_candidates.append({**row, "score": score})

        return {
            "candidates": bm25_candidates,
            "eligible_count": len(eligible_rows_positions),
        }

    if retrieval_path == "vector":
        vector_result = search_vector_index(
            vector_index,
            query_embedding,
            eligible_rows=eligible_rows_positions,
            k=branch_k,
        )

        # vector_result = [(0, 1.0), (1, 0.800000011920929), (2, 0.0), (3, -1.0)]
        vector_candidates = []
        for position, score in vector_result:
            row = rows[position]

            vector_candidates.append({**row, "score": score})

        return {
            "candidates": vector_candidates,
            "eligible_count": len(eligible_rows_positions),
        }

    with trace_stage("retrieval"):
        retrieved_candidates = retrieve_candidates(
            rows,
            keyword_index,
            vector_index,
            question,
            query_embedding,
            doc_id=doc_id,
            language=source_language,
            publisher=publisher,
            k=branch_k,
            rank_constant=rrf_rank_constant,
        )

    if retrieval_path == "rrf":
        rrf_result = retrieved_candidates["rrf"]

        # [ ("r01", 0.03278688524590164), ("r03", 0.03200204813108039), ("r02", 0.016129032258064516), ("r04", 0.015625) ]
        rrf_candidates = []
        for retrieval_id, score in rrf_result:
            row = next(row for row in rows if row["retrieval_id"] == retrieval_id)
            rrf_candidates.append({**row, "score": score})

        return {
            "candidates": rrf_candidates,
            "eligible_count": retrieved_candidates["eligible_count"],
        }

    if retrieval_path == "reranked":
        if rerank is None:
            raise ValueError("rerank is required when retrieval_path is 'reranked'")

        reranked_candidates = []
        if len(retrieved_candidates["rrf"]) >= 1:
            with trace_stage("reranking"):
                reranked_result = rerank(question, rows, retrieved_candidates["rrf"])
            reranked_candidates = reranked_result

        return {
            "candidates": reranked_candidates,
            "eligible_count": retrieved_candidates["eligible_count"],
        }
