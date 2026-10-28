"""Synthetic Evidence Span integrity checks for Build 12 exercise 3.

An exact source slice establishes traceability. Logical support for each
required fact remains a human review decision.
"""

from copy import deepcopy
from dataclasses import replace

import pytest

from knowledge_copilot.corpus.schema import SourceUnit

# isort: split

from knowledge_copilot.evaluation.golden_evidence import validate_fact_evidence


@pytest.fixture
def sources():
    english = SourceUnit(
        unit_id="demo.en#section-1",
        locator="demo#section-1",
        text="Intro.\nKeep  personal data safe.\nEnd.",
        raw_file="demo.en.pdf",
        raw_sha256="a" * 64,
        doc_id="demo",
        language="en",
        source_format="pdf",
        title="Demonstration Document",
        publisher="Example Publisher",
        canonical_url="https://example.org/en/demo.pdf",
        authority="official",
        fetch_date="2026-09-04",
        source_version="2025",
        source_date_kind="versioned",
        source_date_value="2025",
        source_date_precision="year",
        pdf_page_start=3,
        pdf_page_end=4,
    )
    french = replace(
        english,
        unit_id="demo.fr#section-1",
        language="fr",
        text="Introduction.\nProtégez les données.\nFin.",
        raw_file="demo.fr.pdf",
        raw_sha256="b" * 64,
        canonical_url="https://example.org/fr/demo.pdf",
    )
    other = replace(
        english,
        unit_id="other.en#section-2",
        locator="other#section-2",
        doc_id="other",
        text="Define responsibilities clearly.",
        raw_file="other.en.pdf",
        raw_sha256="c" * 64,
        canonical_url="https://example.org/en/other.pdf",
    )
    return {source.unit_id: source for source in (english, french, other)}


def span(source, quote):
    start = source.text.index(quote)
    return {
        "source_unit_id": source.unit_id,
        "locator": source.locator,
        "char_start": start,
        "char_end": start + len(quote),
        "quote": quote,
    }


@pytest.fixture
def facts(sources):
    return [{
        "id": "f1",
        "text": "The document recommends protecting personal data.",
        "evidence": [span(sources["demo.en#section-1"], "Keep  personal data safe.")],
    }]


def test_no_required_facts_is_valid_at_the_evidence_layer(sources):
    assert validate_fact_evidence([], sources) is None


def test_accepts_a_literal_source_relative_span(facts, sources):
    assert validate_fact_evidence(facts, sources) is None


def test_validation_does_not_change_annotations_or_sources(facts, sources):
    before = deepcopy((facts, sources))
    assert validate_fact_evidence(facts, sources) is None
    assert (facts, sources) == before


def test_a_fact_can_accept_english_and_french_evidence_variants(facts, sources):
    facts[0]["evidence"].append(
        span(sources["demo.fr#section-1"], "Protégez les données."),
    )
    assert validate_fact_evidence(facts, sources) is None


def test_an_english_fact_can_use_only_a_french_source(facts, sources):
    facts[0]["evidence"] = [
        span(sources["demo.fr#section-1"], "Protégez les données."),
    ]
    assert validate_fact_evidence(facts, sources) is None


def test_all_declared_variants_must_be_valid_even_if_one_already_matches(facts, sources):
    invalid = span(sources["demo.fr#section-1"], "Protégez les données.")
    invalid["quote"] = "An invented translation."
    facts[0]["evidence"].append(invalid)
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


def test_distinct_facts_may_share_an_evidence_span(facts, sources):
    second = deepcopy(facts[0])
    second.update(id="f2", text="Personal data are the subject of the recommendation.")
    facts.append(second)
    assert validate_fact_evidence(facts, sources) is None


def test_distinct_facts_can_require_different_documents(facts, sources):
    facts.append({
        "id": "f2",
        "text": "The other document recommends defining responsibilities.",
        "evidence": [span(sources["other.en#section-2"], "Define responsibilities clearly.")],
    })
    assert validate_fact_evidence(facts, sources) is None


def test_full_source_text_and_multiline_quotes_are_accepted_exactly(facts, sources):
    source = sources["demo.fr#section-1"]
    facts[0]["evidence"] = [span(source, source.text)]
    assert validate_fact_evidence(facts, sources) is None


@pytest.mark.parametrize("invalid", [None, {}, "facts", 1, True])
def test_requires_a_list_of_facts(sources, invalid):
    with pytest.raises(ValueError):
        validate_fact_evidence(invalid, sources)


@pytest.mark.parametrize("invalid", [None, [], "fact", 1])
def test_each_fact_must_be_a_mapping(sources, invalid):
    with pytest.raises(ValueError):
        validate_fact_evidence([invalid], sources)


@pytest.mark.parametrize("field", ["id", "text", "evidence"])
def test_requires_every_fact_field(facts, sources, field):
    del facts[0][field]
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


def test_rejects_unknown_fact_fields(facts, sources):
    facts[0]["evdience"] = []
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


@pytest.mark.parametrize("field", ["id", "text"])
@pytest.mark.parametrize("invalid", [None, "", " \n\t", 1, []])
def test_fact_identifiers_and_text_must_be_nonblank_strings(
    facts, sources, field, invalid,
):
    facts[0][field] = invalid
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


def test_fact_identifiers_are_unique_within_a_question(facts, sources):
    duplicate = deepcopy(facts[0])
    duplicate["text"] = "A different fact with a reused identifier."
    facts.append(duplicate)
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


@pytest.mark.parametrize("invalid", [None, {}, "evidence", [], 1])
def test_each_fact_requires_a_nonempty_list_of_evidence(facts, sources, invalid):
    facts[0]["evidence"] = invalid
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


@pytest.mark.parametrize("invalid", [None, [], "span", 1])
def test_each_span_must_be_a_mapping(facts, sources, invalid):
    facts[0]["evidence"] = [invalid]
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


@pytest.mark.parametrize(
    "field", ["source_unit_id", "locator", "char_start", "char_end", "quote"],
)
def test_requires_every_span_field(facts, sources, field):
    del facts[0]["evidence"][0][field]
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


def test_rejects_unknown_span_fields(facts, sources):
    facts[0]["evidence"][0]["char_strat"] = 0
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


@pytest.mark.parametrize("field", ["source_unit_id", "locator", "quote"])
@pytest.mark.parametrize("invalid", [None, "", " \n\t", 1, []])
def test_span_identifiers_and_quotes_must_be_nonblank_strings(
    facts, sources, field, invalid,
):
    facts[0]["evidence"][0][field] = invalid
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


def test_unknown_source_unit_is_rejected(facts, sources):
    facts[0]["evidence"][0]["source_unit_id"] = "missing.en#section-1"
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


def test_source_mapping_key_must_match_its_object_identity(facts, sources):
    key = "demo.en#section-1"
    sources[key] = replace(sources[key], unit_id="different.en#section-1")
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


def test_locator_must_match_the_referenced_source(facts, sources):
    facts[0]["evidence"][0]["locator"] = "demo#section-2"
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


@pytest.mark.parametrize(
    "start, end",
    [(-1, 10), (0, 1000), (10, 7), (7, 7), (True, 10),
     (7, False), (7.0, 10), (7, "10"), (None, 10)],
)
def test_offsets_are_integer_nonboolean_source_relative_bounds(
    facts, sources, start, end,
):
    facts[0]["evidence"][0].update(char_start=start, char_end=end)
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


def test_quote_appearing_elsewhere_does_not_validate_wrong_offsets(facts, sources):
    source = sources["demo.en#section-1"]
    row = span(source, "Intro.")
    row.update(char_start=7, char_end=13)
    assert row["quote"] in source.text
    assert row["quote"] != source.text[7:13]
    facts[0]["evidence"] = [row]
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


@pytest.mark.parametrize(
    "quote", ["Keep personal data safe.", "keep  personal data safe.", "Invented quote."],
)
def test_whitespace_case_and_word_changes_are_not_repaired(facts, sources, quote):
    facts[0]["evidence"][0]["quote"] = quote
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


def test_matching_whitespace_only_source_slice_is_not_evidence(facts, sources):
    source = sources["demo.en#section-1"]
    facts[0]["evidence"] = [span(source, "  ")]
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)


@pytest.mark.parametrize("level", ["fact", "span"])
def test_unknown_mixed_type_keys_fail_cleanly(facts, sources, level):
    target = facts[0] if level == "fact" else facts[0]["evidence"][0]
    target.update({None: "Unknown null field", 7: "Unknown integer field"})
    with pytest.raises(ValueError):
        validate_fact_evidence(facts, sources)
