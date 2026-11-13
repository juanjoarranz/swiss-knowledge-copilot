"""Exercise fact ranks with synthetic Retrieval Units and annotations."""

import pytest

from knowledge_copilot.evaluation.fact_ranks import expected_fact_ranks
from knowledge_copilot.retrieval.fragmentation import RetrievalUnit


def unit(source_id: str, text: str, start: int = 0) -> RetrievalUnit:
    return RetrievalUnit(
        retrieval_id=f"{source_id}|test",
        source_unit_id=source_id,
        locator="doc#section",
        doc_id="doc",
        language="en",
        text=text,
        char_start=start,
        char_end=start + len(text),
    )


def span(source_id: str, quote: str, start: int = 0) -> dict:
    return {
        "source_unit_id": source_id,
        "locator": "doc#section",
        "char_start": start,
        "char_end": start + len(quote),
        "quote": quote,
    }


def test_first_supporting_rank_and_missing_fact():
    units = [unit("doc.en#section", "other"), unit("doc.en#section", "proof")]
    facts = [
        {"id": "f1", "evidence": [span("doc.en#section", "proof")]},
        {"id": "f2", "evidence": [span("doc.en#section", "missing")]},
    ]
    assert expected_fact_ranks(units, facts) == {"f1": 2, "f2": None}


def test_any_accepted_span_can_support_a_fact():
    units = [unit("doc.fr#section", "preuve")]
    facts = [{"id": "f1", "evidence": [
        span("doc.en#section", "proof"), span("doc.fr#section", "preuve")
    ]}]
    assert expected_fact_ranks(units, facts) == {"f1": 1}


def test_one_passage_can_support_multiple_facts():
    units = [unit("doc.en#section", "proof")]
    facts = [
        {"id": "f1", "evidence": [span("doc.en#section", "proof")]},
        {"id": "f2", "evidence": [span("doc.en#section", "proof")]},
    ]
    assert expected_fact_ranks(units, facts) == {"f1": 1, "f2": 1}


def test_cutoff_counts_units_even_when_they_share_a_source():
    units = [unit("doc.en#section", "other") for _ in range(5)]
    units.append(unit("doc.en#section", "proof"))
    facts = [{"id": "f1", "evidence": [span("doc.en#section", "proof")]}]
    assert expected_fact_ranks(units, facts) == {"f1": None}
    assert expected_fact_ranks(units, facts, k=6) == {"f1": 6}


def test_first_rank_is_retained_when_multiple_units_match():
    units = [unit("doc.en#section", "proof") for _ in range(2)]
    facts = [{"id": "f1", "evidence": [span("doc.en#section", "proof")]}]
    assert expected_fact_ranks(units, facts) == {"f1": 1}


def test_empty_inputs():
    facts = [{"id": "f1", "evidence": [span("doc.en#section", "proof")]}]
    assert expected_fact_ranks([], facts) == {"f1": None}
    assert expected_fact_ranks([], []) == {}


@pytest.mark.parametrize("invalid_k", [True, 0, -1, 1.5])
def test_invalid_cutoff_is_rejected_even_for_empty_inputs(invalid_k):
    with pytest.raises(ValueError):
        expected_fact_ranks([], [], k=invalid_k)
