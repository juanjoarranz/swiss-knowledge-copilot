"""Offline provenance contract for Build 11 exercise 2.

All passages and URLs are synthetic. These checks establish text and metadata
correspondence, not whether a passage logically supports an answer.
"""

from copy import deepcopy
from dataclasses import asdict, replace

import pytest

from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.generation.evidence import build_cited_passages


@pytest.fixture
def source():
    return SourceUnit(
        unit_id="demo.en#section-1",
        locator="demo#section-1",
        text="\nFirst clause. Second clause.\n",
        raw_file="demo.en.pdf",
        raw_sha256="a" * 64,
        doc_id="demo",
        language="en",
        source_format="pdf",
        title="Demonstration Document",
        publisher="Example Publisher",
        canonical_url="https://example.org/en/demo.pdf",
        authority="unofficial_translation",
        fetch_date="2026-09-04",
        source_version="2025-01-01",
        source_date_kind="in_force",
        source_date_value="2025-01-01",
        source_date_precision="day",
        pdf_page_start=4,
        pdf_page_end=6,
    )


def candidate(source, retrieval_id="unit-1", *, start=1, end=14):
    """Create a Retrieval Unit row with source-relative character offsets."""
    return {
        "retrieval_id": retrieval_id,
        "source_unit_id": source.unit_id,
        "doc_id": source.doc_id,
        "language": source.language,
        "locator": source.locator,
        "text": source.text[start:end],
        "char_start": start,
        "char_end": end,
        "score": 0.75,
        "best_window": {"text": "First", "char_start": 0, "char_end": 5},
    }


def test_empty_selection_returns_no_cited_passages():
    assert build_cited_passages([], {}) == []


def test_builds_an_explicit_source_linked_record(source):
    row = candidate(source)

    result = build_cited_passages([row], {source.unit_id: source})

    assert result == [{
        "citation_id": "S1",
        "retrieval_id": "unit-1",
        "source_unit_id": source.unit_id,
        "text": "First clause.",
        "char_start": 1,
        "char_end": 14,
        "doc_id": "demo",
        "language": "en",
        "locator": "demo#section-1",
        "raw_file": "demo.en.pdf",
        "raw_sha256": "a" * 64,
        "source_format": "pdf",
        "title": "Demonstration Document",
        "publisher": "Example Publisher",
        "canonical_url": "https://example.org/en/demo.pdf",
        "authority": "unofficial_translation",
        "fetch_date": "2026-09-04",
        "source_version": "2025-01-01",
        "source_date_kind": "in_force",
        "source_date_value": "2025-01-01",
        "source_date_precision": "day",
        "pdf_page_start": 4,
        "pdf_page_end": 6,
    }]


def test_assigns_local_citation_ids_in_selection_order_and_is_repeatable(source):
    rows = [
        candidate(source, "second-ranked", start=15, end=29),
        candidate(source, "first-ranked", start=1, end=14),
    ]
    sources = {source.unit_id: source}

    result = build_cited_passages(rows, sources)

    assert [(item["citation_id"], item["retrieval_id"]) for item in result] == [
        ("S1", "second-ranked"), ("S2", "first-ranked"),
    ]
    assert build_cited_passages(rows, sources) == result


def test_preserves_exact_complete_retrieval_text_and_source_metadata(source):
    source = replace(
        source,
        unit_id="demo.fr#section-1",
        text="\nDonnées  sûres.\n",
        language="fr",
        raw_file="demo.fr.pdf",
        canonical_url="https://example.org/fr/demo.pdf",
    )
    row = candidate(source, start=0, end=len(source.text))

    result = build_cited_passages([row], {source.unit_id: source})[0]

    assert result["text"] == source.text
    assert result["text"] != row["best_window"]["text"]
    metadata = asdict(source)
    metadata.pop("unit_id")
    metadata.pop("text")
    assert all(result[key] == value for key, value in metadata.items())
    assert "best_window" not in result
    assert "score" not in result


def test_does_not_modify_inputs_or_alias_the_candidate_record(source):
    rows = [candidate(source)]
    before = deepcopy(rows)
    source_before = asdict(source)
    sources = {source.unit_id: source}

    result = build_cited_passages(rows, sources)
    result[0]["text"] = "changed only in output"

    assert rows == before
    assert asdict(source) == source_before
    assert sources == {source.unit_id: source}


def test_reference_metadata_comes_from_source_instead_of_candidate_extras(source):
    row = candidate(source)
    row.update({
        "canonical_url": "https://example.org/wrong-language",
        "title": "Wrong title",
        "publisher": "Wrong publisher",
        "authority": "Wrong authority",
        "pdf_page_start": 999,
        "fetch_date": "2099-01-01",
    })

    result = build_cited_passages([row], {source.unit_id: source})[0]

    for field in (
        "canonical_url", "title", "publisher", "authority", "pdf_page_start",
        "fetch_date",
    ):
        assert result[field] == getattr(source, field)


def test_french_source_keeps_its_original_language_and_url(source):
    source = replace(
        source,
        unit_id="demo.fr#section-1",
        language="fr",
        text="Première clause.",
        raw_file="demo.fr.pdf",
        canonical_url="https://example.org/fr/demo.pdf",
        authority="official",
    )
    row = candidate(source, start=0, end=len(source.text))

    result = build_cited_passages([row], {source.unit_id: source})[0]

    assert result["language"] == "fr"
    assert result["canonical_url"] == "https://example.org/fr/demo.pdf"
    assert result["source_unit_id"] == "demo.fr#section-1"
    assert result["locator"] == "demo#section-1"


def test_html_and_year_precision_do_not_gain_invented_pages_or_dates(source):
    source = replace(
        source,
        source_format="html",
        raw_file="demo.en.html",
        canonical_url="https://example.org/en/demo",
        source_version="2025",
        source_date_kind="versioned",
        source_date_value="2025",
        source_date_precision="year",
        pdf_page_start=None,
        pdf_page_end=None,
    )

    result = build_cited_passages(
        [candidate(source)], {source.unit_id: source},
    )[0]

    assert result["pdf_page_start"] is None
    assert result["pdf_page_end"] is None
    assert result["source_date_value"] == "2025"
    assert result["source_date_precision"] == "year"
    assert result["source_date_kind"] == "versioned"
    assert result["fetch_date"] == "2026-09-04"


def test_pdf_pages_retain_source_unit_range_without_guessing_a_subpassage_page(source):
    result = build_cited_passages(
        [candidate(source)], {source.unit_id: source},
    )[0]
    assert (result["pdf_page_start"], result["pdf_page_end"]) == (4, 6)


def test_missing_source_is_an_integrity_error(source):
    with pytest.raises(ValueError):
        build_cited_passages([candidate(source)], {})


def test_mapping_key_must_agree_with_source_unit_identity(source):
    wrong_source = replace(source, unit_id="other.en#section-1")
    with pytest.raises(ValueError):
        build_cited_passages([candidate(source)], {source.unit_id: wrong_source})


@pytest.mark.parametrize(
    "field, value",
    [("doc_id", "other"), ("language", "fr"), ("locator", "demo#section-2")],
)
def test_retrieval_identity_fields_must_match_the_parent_source(source, field, value):
    row = candidate(source)
    row[field] = value
    with pytest.raises(ValueError):
        build_cited_passages([row], {source.unit_id: source})


@pytest.mark.parametrize(
    "start, end",
    [(-1, 14), (0, 100), (14, 1), (1, 1), (True, 14), (1, False), (1.5, 14), (1, "14")],
)
def test_invalid_offsets_are_rejected_before_slicing(source, start, end):
    row = candidate(source)
    row.update(char_start=start, char_end=end)
    with pytest.raises(ValueError):
        build_cited_passages([row], {source.unit_id: source})


@pytest.mark.parametrize("text", ["Invented text", "first clause.", "First clause. "])
def test_text_must_match_the_exact_declared_source_slice(source, text):
    row = candidate(source)
    row["text"] = text
    with pytest.raises(ValueError):
        build_cited_passages([row], {source.unit_id: source})


def test_a_quote_existing_elsewhere_does_not_validate_incorrect_offsets(source):
    row = candidate(source)
    row["text"] = source.text[15:29]
    assert row["text"] in source.text
    with pytest.raises(ValueError):
        build_cited_passages([row], {source.unit_id: source})


@pytest.mark.parametrize("retrieval_id", ["", "  ", None, 123, True])
def test_retrieval_ids_must_be_nonempty_strings(source, retrieval_id):
    row = candidate(source, retrieval_id)
    with pytest.raises(ValueError):
        build_cited_passages([row], {source.unit_id: source})


def test_duplicate_retrieval_ids_are_rejected(source):
    row = candidate(source)
    with pytest.raises(ValueError):
        build_cited_passages([row, dict(row)], {source.unit_id: source})


def test_whitespace_only_passage_is_not_citable(source):
    row = candidate(source, start=0, end=1)
    with pytest.raises(ValueError):
        build_cited_passages([row], {source.unit_id: source})
