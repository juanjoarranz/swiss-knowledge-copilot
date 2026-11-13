"""Adapt real local rankings to generation candidates without provider calls.

The vectors are synthetic two-dimensional test data. Reranking is injected;
no language model, embedding request, or Hugging Face download is involved.
"""

from copy import deepcopy
from unittest.mock import Mock

import pytest

from knowledge_copilot.generation.retrieval import retrieve_answer_candidates
from knowledge_copilot.retrieval.bm25 import BM25Index
from knowledge_copilot.retrieval.vector_index import build_vector_index


def make_row(position, text, *, language="en", doc_id="demo-a", publisher="Publisher A"):
    return {
        "row": position, "retrieval_id": f"r{position + 1:02d}",
        "source_unit_id": f"{doc_id}.{language}#section-{position}",
        "doc_id": doc_id, "language": language,
        "locator": f"{doc_id}#section-{position}",
        "text": text, "char_start": 0, "char_end": len(text),
        "source": {"publisher": publisher, "title": "Synthetic source"},
    }


@pytest.fixture
def bundle():
    rows = [
        make_row(0, "transparency evidence"),
        make_row(1, "transparence données", language="fr"),
        make_row(2, "transparency reporting", doc_id="demo-b", publisher="Publisher B"),
        make_row(3, "other material", language="fr", doc_id="demo-b", publisher="Publisher B"),
    ]
    index = build_vector_index([[1, 0], [0.8, 0.6], [0, 1], [-1, 0]])

    def reverse_rank(question, ranked_rows, fused_hits):
        by_id = {row["retrieval_id"]: row for row in ranked_rows}
        return [
            {
                **by_id[retrieval_id], "score": -float(rank),
                "rrf_score": fused_score,
                "best_window": {"text": by_id[retrieval_id]["text"][:3]},
            }
            for rank, (retrieval_id, fused_score) in enumerate(reversed(fused_hits), 1)
        ]

    return {
        "rows": rows,
        "keyword_index": BM25Index({row["retrieval_id"]: row["text"] for row in rows}),
        "vector_index": index,
        "query_embedding": [1, 0],
        "rerank": Mock(side_effect=reverse_rank),
    }


def retrieve(bundle, path, *, question="transparency", **overrides):
    options = {key: value for key, value in bundle.items() if key != "rows"}
    options.update(overrides)
    return retrieve_answer_candidates(
        question, bundle["rows"], retrieval_path=path, **options,
    )


@pytest.mark.parametrize(
    "path, expected_ids",
    [("bm25", ["r01", "r03"]),
     ("vector", ["r01", "r02", "r03", "r04"]),
     ("rrf", ["r01", "r03", "r02", "r04"])],
)
def test_returns_the_selected_rankings_as_full_candidate_rows(bundle, path, expected_ids):
    result = retrieve(bundle, path)
    assert result["eligible_count"] == 4
    assert [row["retrieval_id"] for row in result["candidates"]] == expected_ids
    assert all(isinstance(row["score"], (int, float)) for row in result["candidates"])
    bundle["rerank"].assert_not_called()
    if path == "vector":
        # A negative similarity is retained; it is not an Abstention threshold.
        assert result["candidates"][-1]["score"] < 0


@pytest.mark.parametrize("path", ["bm25", "vector", "rrf"])
def test_mapping_preserves_complete_text_and_provenance_without_mutating_rows(bundle, path):
    before = deepcopy(bundle["rows"])
    result = retrieve(bundle, path)
    assert bundle["rows"] == before
    by_id = {row["retrieval_id"]: row for row in bundle["rows"]}
    for candidate in result["candidates"]:
        original = by_id[candidate["retrieval_id"]]
        assert candidate is not original
        for key, value in original.items():
            assert candidate[key] == value


def test_bm25_does_not_require_a_vector_index_or_query_embedding(bundle):
    result = retrieve(bundle, "bm25", vector_index=None, query_embedding=None)
    assert [row["retrieval_id"] for row in result["candidates"]] == ["r01", "r03"]


def test_vector_retrieval_does_not_require_a_keyword_index(bundle):
    result = retrieve(bundle, "vector", keyword_index=None)
    assert len(result["candidates"]) == 4


@pytest.mark.parametrize("path", ["bm25", "vector", "rrf", "reranked"])
def test_every_route_applies_document_source_language_and_publisher_filters(bundle, path):
    result = retrieve(
        bundle, path, question="transparence",
        doc_id="demo-a", source_language="fr", publisher="Publisher A",
    )
    assert result["eligible_count"] == 1
    assert [row["retrieval_id"] for row in result["candidates"]] == ["r02"]
    if path == "reranked":
        hits = bundle["rerank"].call_args.args[2]
        assert [retrieval_id for retrieval_id, _ in hits] == ["r02"]


@pytest.mark.parametrize("path", ["bm25", "vector", "rrf", "reranked"])
def test_empty_filter_result_returns_no_candidates_and_does_not_rerank(bundle, path):
    result = retrieve(bundle, path, doc_id="absent-document")
    assert result == {"candidates": [], "eligible_count": 0}
    bundle["rerank"].assert_not_called()


def test_reranking_receives_fused_hits_and_its_order_scores_and_metadata_are_preserved(bundle):
    before = deepcopy(bundle["rows"])
    result = retrieve(bundle, "reranked")
    assert result["eligible_count"] == 4
    assert bundle["rerank"].call_count == 1
    question, rows, hits = bundle["rerank"].call_args.args
    assert question == "transparency"
    assert rows == bundle["rows"]
    assert [retrieval_id for retrieval_id, _ in hits] == ["r01", "r03", "r02", "r04"]
    assert [row["retrieval_id"] for row in result["candidates"]] == ["r04", "r02", "r03", "r01"]
    assert [row["score"] for row in result["candidates"]] == [-1.0, -2.0, -3.0, -4.0]
    for candidate in result["candidates"]:
        assert candidate["best_window"]["text"] == candidate["text"][:3]
        assert candidate["text"] != candidate["best_window"]["text"]
        assert "rrf_score" in candidate
    assert bundle["rows"] == before


def test_reranker_failure_propagates_without_falling_back_to_another_path(bundle):
    error = RuntimeError("Synthetic reranker failure")
    bundle["rerank"].side_effect = error
    with pytest.raises(RuntimeError) as exc:
        retrieve(bundle, "reranked")
    assert exc.value is error


@pytest.mark.parametrize("path", ["unknown", "", None, True])
def test_unknown_retrieval_path_is_a_configuration_error(bundle, path):
    with pytest.raises(ValueError):
        retrieve(bundle, path)
    bundle["rerank"].assert_not_called()


@pytest.mark.parametrize(
    "path, missing",
    [("bm25", "keyword_index"), ("vector", "vector_index"),
     ("vector", "query_embedding"), ("rrf", "keyword_index"),
     ("rrf", "vector_index"), ("rrf", "query_embedding"),
     ("reranked", "rerank"), ("reranked", "query_embedding")],
)
def test_missing_resources_for_the_requested_route_raise_a_configuration_error(bundle, path, missing):
    with pytest.raises(ValueError):
        retrieve(bundle, path, **{missing: None})


def test_rrf_preserves_the_complete_union_of_twenty_hits_from_each_branch():
    rows = [
        make_row(i, "transparency evidence" if i < 20 else "other material")
        for i in range(40)
    ]
    # BM25 returns the first twenty; vector search returns the other twenty.
    index = build_vector_index([[0, 1]] * 20 + [[1, 0]] * 20)
    result = retrieve_answer_candidates(
        "transparency", rows, retrieval_path="rrf",
        keyword_index=BM25Index({row["retrieval_id"]: row["text"] for row in rows}),
        vector_index=index, query_embedding=[1, 0],
    )
    assert result["eligible_count"] == 40
    assert len(result["candidates"]) == 40
    assert {row["retrieval_id"] for row in result["candidates"]} == {
        row["retrieval_id"] for row in rows
    }


def test_branch_k_controls_each_retrieval_branch_instead_of_using_a_hidden_twenty():
    rows = [
        make_row(i, "transparency evidence" if i < 3 else "other material")
        for i in range(6)
    ]
    index = build_vector_index([[0, 1]] * 3 + [[1, 0]] * 3)

    result = retrieve_answer_candidates(
        "transparency",
        rows,
        retrieval_path="rrf",
        keyword_index=BM25Index(
            {row["retrieval_id"]: row["text"] for row in rows}
        ),
        vector_index=index,
        query_embedding=[1, 0],
        branch_k=2,
    )

    assert len(result["candidates"]) == 4
    assert {row["retrieval_id"] for row in result["candidates"]} == {
        "r01",
        "r02",
        "r04",
        "r05",
    }


def test_rrf_rank_constant_is_forwarded_to_fusion_and_changes_recorded_scores(bundle):
    default = retrieve(bundle, "rrf")
    configured = retrieve(bundle, "rrf", rrf_rank_constant=1)

    assert default["candidates"][0]["retrieval_id"] == "r01"
    assert configured["candidates"][0]["retrieval_id"] == "r01"
    assert default["candidates"][0]["score"] != configured["candidates"][0]["score"]
    assert configured["candidates"][0]["score"] == 1.0


@pytest.mark.parametrize(
    "override",
    [
        {"branch_k": True},
        {"branch_k": 0},
        {"branch_k": 1.5},
        {"rrf_rank_constant": True},
        {"rrf_rank_constant": 0},
        {"rrf_rank_constant": 1.5},
    ],
)
def test_branch_and_fusion_settings_must_be_positive_integers(bundle, override):
    with pytest.raises(ValueError):
        retrieve(bundle, "rrf", **override)

    bundle["rerank"].assert_not_called()
