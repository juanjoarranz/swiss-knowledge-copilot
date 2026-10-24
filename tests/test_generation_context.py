"""Offline behavioral contract for Build 11 exercise 1.

Synthetic character counts stand in for model-token counts. The production
caller must inject the generation model's tokenizer; selection is independent
of tokenization, retrieval scores and provider access.
"""

from copy import deepcopy

import pytest

from knowledge_copilot.generation.context import select_context


def passage(retrieval_id, text, *, source="doc:en#section", start=0):
    """Create the minimal selection record, retaining extra metadata."""
    return {
        "retrieval_id": retrieval_id,
        "source_unit_id": source,
        "text": text,
        "char_start": start,
        "char_end": start + len(text),
        "locator": "section",
        "language": source.split(":")[1].split("#")[0],
    }


def excluded(retrieval_id, reason):
    return {"retrieval_id": retrieval_id, "reason": reason}


def test_empty_candidates_return_an_explicit_empty_context():
    assert select_context([], count_tokens=len) == {
        "selected": [], "excluded": [], "source_tokens": 0,
    }


def test_preserves_ranking_and_records_without_mutating_input():
    candidates = [
        passage("first", "Bravo", source="b:fr#section"),
        passage("second", "Alpha", source="a:en#section"),
    ]
    before = deepcopy(candidates)

    result = select_context(candidates, count_tokens=len)

    assert result == {
        "selected": before, "excluded": [], "source_tokens": 10,
    }
    assert candidates == before


def test_uses_complete_retrieval_text_instead_of_the_best_scoring_window():
    candidate = passage("whole", "ABCDE")
    candidate["best_window"] = {"text": "AB", "char_start": 0, "char_end": 2}

    result = select_context([candidate], count_tokens=len, max_source_tokens=5)

    assert result["selected"] == [candidate]
    assert result["source_tokens"] == 5


def test_exact_budget_fit_is_accepted():
    candidate = passage("fits", "ABCDE")
    result = select_context([candidate], count_tokens=len, max_source_tokens=5)
    assert result == {
        "selected": [candidate], "excluded": [], "source_tokens": 5,
    }


def test_oversized_passage_is_excluded_whole_and_later_passages_are_examined():
    candidates = [
        passage("large", "ABCDEFGHIJ"),
        passage("small", "XYZ", source="other:fr#section"),
    ]
    result = select_context(candidates, count_tokens=len, max_source_tokens=3)
    assert result == {
        "selected": [candidates[1]],
        "excluded": [excluded("large", "token_budget")],
        "source_tokens": 3,
    }


def test_budget_is_cumulative_and_skip_does_not_stop_selection():
    candidates = [
        passage("first", "ABC", source="a:en#section"),
        passage("too-large", "DEFG", source="b:en#section"),
        passage("last", "HI", source="c:en#section"),
    ]
    result = select_context(candidates, count_tokens=len, max_source_tokens=5)
    assert result == {
        "selected": [candidates[0], candidates[2]],
        "excluded": [excluded("too-large", "token_budget")],
        "source_tokens": 5,
    }


def test_default_limit_is_eight_and_every_remaining_candidate_is_recorded():
    candidates = [
        passage(str(index), "X", source=f"doc{index}:en#section")
        for index in range(10)
    ]
    result = select_context(candidates, count_tokens=len)
    assert result == {
        "selected": candidates[:8],
        "excluded": [excluded("8", "passage_limit"), excluded("9", "passage_limit")],
        "source_tokens": 8,
    }


def test_default_source_budget_is_six_thousand():
    candidates = [
        passage("large", "A" * 6001),
        passage("fits", "B" * 6000, source="other:fr#section"),
    ]
    result = select_context(candidates, count_tokens=len)
    assert result["selected"] == [candidates[1]]
    assert result["excluded"] == [excluded("large", "token_budget")]
    assert result["source_tokens"] == 6000


def test_custom_passage_limit_is_respected():
    candidates = [
        passage("first", "A", source="a:en#section"),
        passage("second", "B", source="b:en#section"),
    ]
    result = select_context(candidates, count_tokens=len, max_passages=1)
    assert result["selected"] == candidates[:1]
    assert result["excluded"] == [excluded("second", "passage_limit")]


@pytest.mark.parametrize("text", ["", " \n\t"])
def test_empty_or_whitespace_only_text_is_excluded(text):
    result = select_context([passage("empty", text)], count_tokens=len)
    assert result == {
        "selected": [], "excluded": [excluded("empty", "empty_text")],
        "source_tokens": 0,
    }


def test_same_source_interval_is_redundant_even_with_a_different_retrieval_id():
    candidates = [passage("first", "ABCDE"), passage("copy", "ABCDE")]
    result = select_context(candidates, count_tokens=len)
    assert result["selected"] == candidates[:1]
    assert result["excluded"] == [excluded("copy", "redundant")]
    assert result["source_tokens"] == 5


def test_contained_interval_is_redundant():
    candidates = [passage("whole", "ABCDE"), passage("inside", "BCD", start=1)]
    result = select_context(candidates, count_tokens=len)
    assert result["selected"] == candidates[:1]
    assert result["excluded"] == [excluded("inside", "redundant")]


def test_coverage_from_multiple_selected_intervals_can_make_a_unit_redundant():
    candidates = [
        passage("left", "ABC", start=0),
        passage("right", "DEF", start=3),
        passage("covered", "BCDE", start=1),
    ]
    result = select_context(candidates, count_tokens=len)
    assert result["selected"] == candidates[:2]
    assert result["excluded"] == [excluded("covered", "redundant")]
    assert result["source_tokens"] == 6


def test_a_gap_in_coverage_does_not_make_a_passage_redundant():
    candidates = [
        passage("left", "AB", start=0),
        passage("right", "EF", start=4),
        passage("gap", "BCD", start=1),
    ]
    result = select_context(candidates, count_tokens=len)
    assert result["selected"] == candidates
    assert result["excluded"] == []
    assert result["source_tokens"] == 7


def test_partial_overlap_keeps_whole_text_and_counts_all_supplied_tokens():
    candidates = [passage("left", "ABCD"), passage("right", "CDEF", start=2)]
    result = select_context(candidates, count_tokens=len)
    assert result["selected"] == candidates
    assert result["excluded"] == []
    assert result["source_tokens"] == 8


def test_an_excluded_interval_does_not_count_as_selected_coverage():
    candidates = [passage("large", "ABCDE"), passage("inside", "BC", start=1)]
    result = select_context(candidates, count_tokens=len, max_source_tokens=2)
    assert result["selected"] == candidates[1:]
    assert result["excluded"] == [excluded("large", "token_budget")]


def test_equal_text_in_different_sources_or_languages_keeps_provenance():
    candidates = [
        passage("en", "ABC", source="a:en#section"),
        passage("fr", "ABC", source="a:fr#section"),
        passage("other", "ABC", source="b:en#section"),
    ]
    result = select_context(candidates, count_tokens=len)
    assert result["selected"] == candidates
    assert result["excluded"] == []


def test_counter_is_injected_and_text_is_preserved_verbatim():
    candidate = passage("french", "\nDonnées sûres.\n", source="a:fr#section")
    calls = []

    def count_tokens(text):
        calls.append(text)
        return 2

    result = select_context([candidate], count_tokens=count_tokens, max_source_tokens=2)
    assert result["selected"] == [candidate]
    assert result["source_tokens"] == 2
    assert calls == [candidate["text"]]


def test_reason_precedence_is_empty_then_redundant_then_limit_then_budget():
    candidates = [
        passage("first", "ABCDE"),
        passage("empty", ""),
        passage("copy", "ABCDE"),
        passage("new", "XYZ", source="b:en#section"),
    ]
    result = select_context(
        candidates, count_tokens=len, max_passages=1, max_source_tokens=5,
    )
    assert result["excluded"] == [
        excluded("empty", "empty_text"),
        excluded("copy", "redundant"),
        excluded("new", "passage_limit"),
    ]


@pytest.mark.parametrize("field", ["max_passages", "max_source_tokens"])
@pytest.mark.parametrize("value", [-1, True, 1.5, "8"])
def test_limits_must_be_nonnegative_integers_excluding_booleans(field, value):
    with pytest.raises((TypeError, ValueError)):
        select_context([], count_tokens=len, **{field: value})


@pytest.mark.parametrize(
    "limits, reason",
    [({"max_passages": 0}, "passage_limit"), ({"max_source_tokens": 0}, "token_budget")],
)
def test_zero_limits_yield_an_explicit_empty_context(limits, reason):
    result = select_context([passage("one", "A")], count_tokens=len, **limits)
    assert result == {
        "selected": [], "excluded": [excluded("one", reason)], "source_tokens": 0,
    }
