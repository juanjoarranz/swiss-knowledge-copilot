from copy import deepcopy

import pytest

from knowledge_copilot.retrieval import reranker


def make_row(retrieval_id, start=0):
    text = f"{retrieval_id} passage content {retrieval_id}"
    return {
        "retrieval_id": retrieval_id,
        "source_unit_id": "demo.en#section-1",
        "locator": "demo#section-1",
        "doc_id": "demo",
        "language": "en",
        "source": {"publisher": "Demo publisher"},
        "char_start": start,
        "char_end": start + len(text),
        "text": text,
    }


def install_scoring_stubs(monkeypatch, scores_by_text):
    calls = []

    def prepare(tokenizer, query, passage, *, max_sequence_tokens, overlap_tokens):
        calls.append((passage, max_sequence_tokens, overlap_tokens))
        split = len(passage) // 2
        return [
            {
                "token_start": start,
                "token_end": end,
                "char_start": start,
                "char_end": end,
                "text": passage[start:end],
                "pair_tokens": end - start + 5,
            }
            for start, end in ((0, split), (split, len(passage)))
        ]

    def score(model, tokenizer, query, windows, *, batch_size, max_sequence_tokens):
        assert batch_size == 3
        assert max_sequence_tokens == 100
        return [
            {**window, "score": scores_by_text[window["text"]]} for window in windows
        ]

    monkeypatch.setattr(reranker, "prepare_rerank_windows", prepare)
    monkeypatch.setattr(reranker, "score_windows", score)
    return calls


def run_reranking(rows, hits, candidate_limit=20):
    return reranker.rerank_candidates(
        object(),
        object(),
        "Example query",
        rows,
        hits,
        candidate_limit=candidate_limit,
        batch_size=3,
        max_sequence_tokens=100,
        overlap_tokens=2,
    )


def test_reranking_limits_candidates_and_preserves_winning_source_offsets(monkeypatch):
    rows = [make_row("a", 100), make_row("b", 200), make_row("c", 300)]
    hits = [("a", 0.03), ("b", 0.02), ("c", 0.01)]
    before = deepcopy((rows, hits))
    scores = {}
    for row, values in zip(rows, ((1.0, 2.0), (3.0, 5.0), (99.0, 100.0)), strict=True):
        split = len(row["text"]) // 2
        scores[row["text"][:split]] = values[0]
        scores[row["text"][split:]] = values[1]
    calls = install_scoring_stubs(monkeypatch, scores)

    result = run_reranking(rows, hits, candidate_limit=2)
    assert [item["retrieval_id"] for item in result] == ["b", "a"]
    assert calls == [(rows[0]["text"], 100, 2), (rows[1]["text"], 100, 2)]
    assert (rows, hits) == before
    for item, original, rank, rrf_score, score in (
        (result[0], rows[1], 2, 0.02, 5.0),
        (result[1], rows[0], 1, 0.03, 2.0),
    ):
        assert all(item[key] == value for key, value in original.items())
        assert item["rrf_rank"] == rank
        assert item["rrf_score"] == rrf_score
        assert item["score"] == score
        assert item["window_count"] == 2
        window = item["best_window"]
        assert window["score"] == score
        assert window["text"] == original["text"][window["char_start"]:window["char_end"]]
        assert window["source_char_start"] == original["char_start"] + window["char_start"]
        assert window["source_char_end"] == original["char_start"] + window["char_end"]
        assert item is not original


def test_equal_scores_are_sorted_by_retrieval_id(monkeypatch):
    rows = [make_row("b"), make_row("a")]
    scores = {}
    for row in rows:
        split = len(row["text"]) // 2
        scores[row["text"][:split]] = -2.0
        scores[row["text"][split:]] = -1.0
    install_scoring_stubs(monkeypatch, scores)

    result = run_reranking(rows, [("b", 0.03), ("a", 0.02)])

    assert [item["retrieval_id"] for item in result] == ["a", "b"]
    assert [item["score"] for item in result] == [-1.0, -1.0]


def test_empty_candidates_do_not_prepare_or_score_windows(monkeypatch):
    calls = install_scoring_stubs(monkeypatch, {})

    assert run_reranking([make_row("a")], []) == []
    assert calls == []


@pytest.mark.parametrize("candidate_limit", [True, 0, -1, 1.5])
def test_invalid_candidate_limit_is_rejected_even_without_hits(candidate_limit):
    with pytest.raises(ValueError):
        run_reranking([], [], candidate_limit=candidate_limit)


def test_unknown_candidate_id_is_rejected():
    with pytest.raises(ValueError, match="Unknown retrieval ID"):
        run_reranking([make_row("a")], [("missing", 0.03)])


def test_duplicate_row_ids_are_rejected():
    with pytest.raises(ValueError, match="unique"):
        run_reranking([make_row("a"), make_row("a", 100)], [])
