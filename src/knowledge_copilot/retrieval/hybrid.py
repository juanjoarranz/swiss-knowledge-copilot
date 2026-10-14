from time import perf_counter

import faiss

from knowledge_copilot.retrieval.bm25 import BM25Index
from knowledge_copilot.retrieval.filters import select_eligible_rows
from knowledge_copilot.retrieval.fusion import reciprocal_rank_fusion
from knowledge_copilot.retrieval.keyword import search_bm25
from knowledge_copilot.retrieval.vector_index import search_vector_index


def retrieve_candidates(
    rows: list[dict],
    keyword_index: BM25Index,
    vector_index: faiss.IndexFlatIP,
    query: str,
    query_embedding: list[float],
    *,
    doc_id: str | None = None,
    language: str | None = None,
    publisher: str | None = None,
    k: int = 20,
    rank_constant: int = 60,
) -> dict:
    """Retrieve filtered BM25 and vector candidates and fuse their rankings.

    Validate row/index consistency, apply metadata filters to both search
    branches, and combine their ordered retrieval IDs using reciprocal rank
    fusion (RRF). Vector positions are mapped to row retrieval IDs before fusion.

    Args:
        rows: Records with unique, non-empty string ``retrieval_id`` values,
            ordered to match the vectors in ``vector_index``.
        keyword_index: BM25 index containing exactly the retrieval IDs in rows.
        vector_index: FAISS inner-product index with one vector per row.
        query: Text query used for BM25 search.
        query_embedding: Query vector compatible with the FAISS index.
        doc_id: Optional document ID filter.
        language: Optional language filter.
        publisher: Optional publisher filter.
        k: Maximum number of candidates requested from each search branch.
        rank_constant: Constant passed to RRF to control rank weighting.

    Returns:
        A dictionary with ``eligible_count`` (number of rows passing filters),
        ``bm25`` and ``vector`` (ordered retrieval ID/score pairs), and ``rrf``
        (fused retrieval ID/score pairs). Scores from the two search branches
        are not directly combined; fusion uses their ranks. The fused results
        are not truncated to ``k``.
        ``timings_ms`` contains elapsed times in milliseconds for validation,
        filters, BM25 search, vector search (including retrieval ID mapping),
        RRF, and the total retrieval operation, under the keys ``validation``,
        ``filters``, ``bm25``, ``vector``, ``rrf``, and ``total``.

    Raises:
        ValueError: If row and vector counts differ, retrieval IDs are missing,
            invalid, or duplicated, or row IDs do not match the BM25 index IDs.
            These checks run even when no rows pass the filters.

    Note:
        Size and ID checks cannot verify vector/text correspondence or vector
        ordering; these must be ensured when loading the index bundle.
    """

    total_started = perf_counter()
    timings_ms = {}
    started = perf_counter()

    # Validations
    """
    Detect mismatched rows and indexes even when filters return no candidates.
    These checks validate sizes and IDs. Matching vectors, texts, and positions
    still depends on correctly loading the validated bundle.
    """
    if len(rows) != vector_index.ntotal:
        raise ValueError(
            f"Row count ({len(rows)}) must match vector index size ({vector_index.ntotal})"
        )

    for row in rows:
        retrieval_id = row.get("retrieval_id")
        if (
            retrieval_id is None
            or not isinstance(retrieval_id, str)
            or retrieval_id.strip() == ""
        ):
            raise ValueError("Each row must have a non-empty string 'retrieval_id'.")

    retrieval_ids = {row["retrieval_id"] for row in rows}
    if len(retrieval_ids) != len(rows):
        raise ValueError("Row retrieval IDs must be unique.")

    term_frecuencies = {key for key in keyword_index.term_frequencies}
    if retrieval_ids != term_frecuencies:
        raise ValueError("Row retrieval IDs must match the IDs in the BM25 index.")

    timings_ms["validation"] = (perf_counter() - started) * 1000
    started = perf_counter()

    # 1. Eligible row positions are obtained with `select_eligible_rows`.
    eligible_rows_positions = select_eligible_rows(
        rows,
        doc_id=doc_id,
        language=language,
        publisher=publisher,
    )

    # 2. Eligible positions are converted into a set of `retrieval_id` values for BM25.
    """
    Eligible row positions are mapped to their IDs: FAISS uses positions (0, 1, 2),
    while BM25 uses retrieval_id values ("a", "b", "c").
    For example, eligible positions {0, 1} correspond to {"a", "b"} when those
    IDs are stored in the corresponding entries in rows.
    """
    eligible_ids = {
        rows[position]["retrieval_id"] for position in eligible_rows_positions
    }

    timings_ms["filters"] = (perf_counter() - started) * 1000
    started = perf_counter()

    # 3. BM25 search is performed with the eligible IDs and `k`.
    top_keyword_units = search_bm25(
        keyword_index, query, eligible_ids=eligible_ids, k=k
    )

    timings_ms["bm25"] = (perf_counter() - started) * 1000
    started = perf_counter()

    # 4. Vector search is performed with the same eligible positions and `k`.
    top_vectors = search_vector_index(
        vector_index, query_embedding, k, eligible_rows_positions
    )

    # 5. Vector results (position, score) are mapped to (retrieval_id, score) in order.
    top_vector_units = [
        (rows[position]["retrieval_id"], score) for position, score in top_vectors
    ]

    timings_ms["vector"] = (perf_counter() - started) * 1000
    started = perf_counter()

    # 6. Ordered IDs from both branches are extracted and passed to RRF.
    rankings = []
    keyword_hits = [retrieval_id for retrieval_id, _ in top_keyword_units]
    rankings.append(keyword_hits)

    vector_hits = [retrieval_id for retrieval_id, _ in top_vector_units]
    rankings.append(vector_hits)

    fused_hits = reciprocal_rank_fusion(rankings, rank_constant=rank_constant)

    timings_ms["rrf"] = (perf_counter() - started) * 1000

    timings_ms["total"] = (perf_counter() - total_started) * 1000

    return {
        "eligible_count": len(eligible_rows_positions),
        "bm25": top_keyword_units,
        "vector": top_vector_units,
        "rrf": fused_hits,
        "timings_ms": timings_ms,
    }
