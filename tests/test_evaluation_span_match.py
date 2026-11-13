"""Check whether a Retrieval Unit contains an annotated Evidence Span."""

import pytest

from knowledge_copilot.evaluation.span_match import retrieval_unit_contains_span
from knowledge_copilot.retrieval.fragmentation import RetrievalUnit


def make_unit(
    *,
    source_id: str = "doc.en#section-1",
    start: int = 10,
    text: str = "A risk assessment is required.",
) -> RetrievalUnit:
    return RetrievalUnit(
        retrieval_id=f"{source_id}|b:test:0000",
        source_unit_id=source_id,
        locator="doc#section-1",
        doc_id="doc",
        language="en",
        text=text,
        char_start=start,
        char_end=start + len(text),
    )


def make_span(*, start: int = 10, source_id: str = "doc.en#section-1") -> dict:
    quote = "A risk assessment is required."
    return {
        "source_unit_id": source_id,
        "locator": "doc#section-1",
        "char_start": start,
        "char_end": start + len(quote),
        "quote": quote,
    }


def test_complete_span_at_both_boundaries_is_a_hit():
    assert retrieval_unit_contains_span(make_unit(), make_span()) is True


def test_span_inside_a_larger_unit_is_a_hit():
    unit = make_unit(start=5, text="12345A risk assessment is required. extra")
    assert retrieval_unit_contains_span(unit, make_span()) is True


@pytest.mark.parametrize(
    ("start", "text"),
    [
        (10, "A risk assessment"),
        (12, "risk assessment is required."),
        (50, "A risk assessment is required."),
    ],
)
def test_partial_or_wrong_position_is_not_a_hit(start, text):
    assert retrieval_unit_contains_span(make_unit(start=start, text=text), make_span()) is False


def test_matching_locator_and_quote_from_another_source_variant_is_not_a_hit():
    span = make_span(source_id="doc.fr#section-1")
    assert retrieval_unit_contains_span(make_unit(), span) is False


def test_wrong_text_at_annotated_offsets_is_not_a_hit():
    unit = make_unit(text="X risk assessment is required.")
    assert retrieval_unit_contains_span(unit, make_span()) is False


def test_quote_elsewhere_in_unit_does_not_replace_annotated_position():
    unit = make_unit(start=10, text="X risk assessment is required. A risk assessment is required.")
    assert retrieval_unit_contains_span(unit, make_span()) is False
