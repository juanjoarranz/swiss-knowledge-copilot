from math import isfinite

import pytest

from knowledge_copilot.retrieval.bm25 import BM25Index
from knowledge_copilot.retrieval.hybrid import retrieve_candidates
from knowledge_copilot.retrieval.keyword import search_bm25
from knowledge_copilot.retrieval.vector_index import (
    build_vector_index,
    search_vector_index,
)


def make_row(
    retrieval_id: str,
    text: str = "data protection",
    *,
    doc_id: str = "demo",
    language: str = "en",
    publisher: str = "Demo",
) -> dict:
    """Create synthetic metadata without loading the Corpus or calling APIs."""
    return {
        "retrieval_id": retrieval_id,
        "text": text,
        "doc_id": doc_id,
        "language": language,
        "source": {"publisher": publisher},
    }


def test_hybrid_uses_shared_filters_and_fuses_ranks():
    rows = [
        make_row("a"),
        make_row("b", "public guidance"),
        make_row("c", language="fr"),
        make_row("d", doc_id="other"),
        make_row("e", publisher="Other"),
    ]
    keyword_index = BM25Index({row["retrieval_id"]: row["text"] for row in rows})
    vector_index = build_vector_index([
        [1.0, 0.0],
        [0.8, 0.6],
        [1.0, 0.0],
        [1.0, 0.0],
        [1.0, 0.0],
    ])

    result = retrieve_candidates(
        rows,
        keyword_index,
        vector_index,
        "data",
        [1.0, 0.0],
        doc_id="demo",
        language="en",
        publisher="Demo",
    )

    assert result["eligible_count"] == 2
    assert [unit_id for unit_id, _ in result["bm25"]] == ["a"]
    assert [unit_id for unit_id, _ in result["vector"]] == ["a", "b"]
    assert [unit_id for unit_id, _ in result["rrf"]] == ["a", "b"]
    assert dict(result["rrf"]) == pytest.approx({"a": 2 / 61, "b": 1 / 62})


def test_hybrid_filters_before_branch_cutoffs():
    rows = [make_row(f"excluded-{position:02d}", "data") for position in range(25)]
    rows.append(make_row("eligible", "data " + "public " * 50, doc_id="eligible-doc"))
    keyword_index = BM25Index({row["retrieval_id"]: row["text"] for row in rows})
    vector_index = build_vector_index([[1.0, 0.0]] * 25 + [[0.0, 1.0]])

    # Establish that filtering after either top-20 cutoff would lose the unit.
    scores = keyword_index.score("data")
    assert all(scores[row["retrieval_id"]] > scores["eligible"] for row in rows[:-1])
    assert "eligible" not in dict(search_bm25(keyword_index, "data", k=20))
    assert 25 not in dict(search_vector_index(vector_index, [1.0, 0.0], k=20))

    result = retrieve_candidates(
        rows,
        keyword_index,
        vector_index,
        "data",
        [1.0, 0.0],
        doc_id="eligible-doc",
        k=20,
    )

    assert result["eligible_count"] == 1
    assert result["bm25"] == [("eligible", scores["eligible"])]
    assert result["vector"] == [("eligible", 0.0)]
    assert [unit_id for unit_id, _ in result["rrf"]] == ["eligible"]
    assert dict(result["rrf"])["eligible"] == pytest.approx(2 / 61)


def test_hybrid_rejects_mismatched_indexes_with_empty_filter():
    rows = [make_row("a")]
    keyword_index = BM25Index({"b": "data protection"})
    vector_index = build_vector_index([[1.0, 0.0]])

    with pytest.raises(ValueError, match="BM25"):
        retrieve_candidates(
            rows,
            keyword_index,
            vector_index,
            "data",
            [1.0, 0.0],
            doc_id="missing",
        )


def test_hybrid_empty_filter_returns_empty_rankings_and_timings():
    rows = [make_row("a")]
    keyword_index = BM25Index({"a": rows[0]["text"]})
    vector_index = build_vector_index([[1.0, 0.0]])

    result = retrieve_candidates(
        rows,
        keyword_index,
        vector_index,
        "data",
        [1.0, 0.0],
        doc_id="missing",
    )

    assert result["eligible_count"] == 0
    assert result["bm25"] == []
    assert result["vector"] == []
    assert result["rrf"] == []

    timings = result["timings_ms"]
    stages = {"validation", "filters", "bm25", "vector", "rrf"}
    assert set(timings) == stages | {"total"}
    assert all(isfinite(value) and value >= 0 for value in timings.values())
    assert timings["total"] >= sum(timings[stage] for stage in stages)
