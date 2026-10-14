import pytest

from knowledge_copilot.retrieval.reranker import select_best_window


def make_scored_window(start, end, score):
    """Create a scored window whose provenance must survive selection."""
    return {
        "token_start": start,
        "token_end": end,
        "char_start": start,
        "char_end": end,
        "text": f"Original passage slice {start}:{end}",
        "pair_tokens": 20,
        "score": score,
        "retrieval_id": "demo.en#section-1|a:whole:v1:0000",
        "source_unit_id": "demo.en#section-1",
        "locator": "demo#section-1",
    }


def test_best_window_preserves_all_fields_and_returns_a_copy():
    windows = [
        make_scored_window(0, 5, 1.0),
        make_scored_window(4, 9, 3.0),
        make_scored_window(8, 13, 2.0),
    ]
    before = [dict(window) for window in windows]

    best = select_best_window(windows)

    assert best == windows[1]
    assert best is not windows[1]
    assert windows == before
    best["score"] = 999
    assert windows[1]["score"] == 3.0


def test_best_window_breaks_ties_by_character_start_then_end():
    windows = [
        make_scored_window(4, 9, 2.0),
        make_scored_window(0, 8, 2.0),
        make_scored_window(0, 5, 2.0),
    ]

    assert select_best_window(windows) == windows[2]
    assert select_best_window(list(reversed(windows))) == windows[2]


def test_negative_scores_remain_valid_ranking_scores():
    windows = [make_scored_window(0, 5, -3.0), make_scored_window(4, 9, -1.0)]

    assert select_best_window(windows) == windows[1]


def test_empty_scored_windows_are_rejected():
    with pytest.raises(ValueError):
        select_best_window([])


@pytest.mark.parametrize("invalid_score", [True, float("nan"), float("inf"), -float("inf"), "2", None])
def test_invalid_score_is_rejected_even_if_another_window_is_valid(invalid_score):
    windows = [make_scored_window(0, 5, 3.0), make_scored_window(4, 9, invalid_score)]

    with pytest.raises(ValueError):
        select_best_window(windows)
