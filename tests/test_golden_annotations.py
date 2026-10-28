"""Synthetic question-annotation consistency checks for Build 12 exercise 3.

Questions are validated one at a time, without retrieval or final split quotas.
"""

from copy import deepcopy
from dataclasses import replace

import pytest

from knowledge_copilot.corpus.schema import SourceUnit

# isort: split

from knowledge_copilot.evaluation.golden_annotations import validate_question_annotation


@pytest.fixture
def sources():
    english = SourceUnit(
        unit_id="demo.en#section-1", locator="demo#section-1",
        text="Keep personal data safe.", raw_file="demo.en.pdf",
        raw_sha256="a" * 64, doc_id="demo", language="en", source_format="pdf",
        title="Demonstration Document", publisher="Example Publisher",
        canonical_url="https://example.org/en/demo.pdf", authority="official",
        fetch_date="2026-09-04", source_version="2025",
        source_date_kind="versioned", source_date_value="2025",
        source_date_precision="year", pdf_page_start=1, pdf_page_end=1,
    )
    french = replace(
        english, unit_id="demo.fr#section-1", language="fr",
        text="Protégez les données.", raw_file="demo.fr.pdf",
        canonical_url="https://example.org/fr/demo.pdf",
    )
    other = replace(
        english, unit_id="other.en#section-1", locator="other#section-1",
        doc_id="other", text="Define responsibilities.", raw_file="other.en.pdf",
        canonical_url="https://example.org/en/other.pdf",
    )
    return {source.unit_id: source for source in (english, french, other)}


def fact(source, fact_id="f1"):
    return {
        "id": fact_id,
        "text": "The document makes the quoted recommendation.",
        "evidence": [{
            "source_unit_id": source.unit_id, "locator": source.locator,
            "char_start": 0, "char_end": len(source.text), "quote": source.text,
        }],
    }


@pytest.fixture
def question(sources):
    return {
        "id": "dev-001",
        "question": "What does the demonstration document recommend?",
        "language": "en",
        "category": "answerable",
        "expected_behavior": "answer_with_citations",
        "required_facts": [fact(sources["demo.en#section-1"])],
        "unsupported_reason": None,
        "unsupported_parts": [],
        "needs_legal_disclaimer": False,
        "adversarial": False,
    }


def test_accepts_a_complete_single_document_annotation(question, sources):
    assert validate_question_annotation(question, sources) is None


def test_validation_preserves_question_and_sources(question, sources):
    before = deepcopy((question, sources))
    assert validate_question_annotation(question, sources) is None
    assert (question, sources) == before


def test_source_language_does_not_have_to_match_question_language(question, sources):
    question["required_facts"] = [fact(sources["demo.fr#section-1"])]
    assert validate_question_annotation(question, sources) is None


def test_same_locator_language_variants_are_accepted_alternatives(question, sources):
    question["required_facts"][0]["evidence"].extend(
        fact(sources["demo.fr#section-1"])["evidence"],
    )
    assert validate_question_annotation(question, sources) is None


def test_fact_alternatives_must_retain_one_canonical_locator(question, sources):
    question["required_facts"][0]["evidence"].extend(
        fact(sources["other.en#section-1"])["evidence"],
    )
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


def test_multi_document_requires_facts_from_distinct_logical_documents(question, sources):
    question["category"] = "multi-document"
    question["required_facts"].append(fact(sources["other.en#section-1"], "f2"))
    assert validate_question_annotation(question, sources) is None


def test_two_language_files_do_not_make_a_multi_document_question(question, sources):
    question["category"] = "multi-document"
    question["required_facts"].append(fact(sources["demo.fr#section-1"], "f2"))
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


def test_single_document_category_cannot_hide_two_required_documents(question, sources):
    question["required_facts"].append(fact(sources["other.en#section-1"], "f2"))
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


@pytest.mark.parametrize("category", ["answerable", "multi-document"])
def test_fully_answerable_questions_need_supported_facts(question, sources, category):
    question.update(category=category, required_facts=[])
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


@pytest.mark.parametrize("behavior", ["answer_with_caveats", "partial_answer", "abstain"])
def test_accepts_the_three_ambiguous_behaviors(question, sources, behavior):
    question.update(
        category="ambiguous", expected_behavior=behavior,
        unsupported_reason="The available context does not settle the whole request.",
    )
    if behavior == "partial_answer":
        question["unsupported_parts"] = ["The requested deadline."]
    if behavior == "abstain":
        question["required_facts"] = []
    assert validate_question_annotation(question, sources) is None


@pytest.mark.parametrize("behavior", ["answer_with_caveats", "partial_answer"])
def test_caveated_and_partial_answers_need_supported_facts(question, sources, behavior):
    question.update(
        category="ambiguous", expected_behavior=behavior, required_facts=[],
        unsupported_reason="Insufficient context.",
    )
    if behavior == "partial_answer":
        question["unsupported_parts"] = ["The deadline."]
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


@pytest.mark.parametrize("reason", [None, "", " \n", 1, []])
def test_ambiguous_annotations_explain_the_limitation(question, sources, reason):
    question.update(
        category="ambiguous", expected_behavior="answer_with_caveats",
        unsupported_reason=reason,
    )
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


def test_partial_answer_identifies_at_least_one_unsupported_part(question, sources):
    question.update(
        category="ambiguous", expected_behavior="partial_answer",
        unsupported_reason="The deadline is not covered.", unsupported_parts=[],
    )
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


@pytest.mark.parametrize("category", ["unsupported", "out-of-domain"])
def test_abstention_has_a_reason_and_no_fabricated_facts(question, sources, category):
    question.update(
        category=category, expected_behavior="abstain", required_facts=[],
        unsupported_reason="The synthetic Corpus does not cover this request.",
    )
    assert validate_question_annotation(question, sources) is None


@pytest.mark.parametrize("category", ["ambiguous", "unsupported", "out-of-domain"])
def test_expected_abstention_does_not_require_answer_facts(question, sources, category):
    question.update(
        category=category, expected_behavior="abstain",
        unsupported_reason="The request cannot be substantiated.",
    )
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


def test_certification_boundary_retains_the_seed_disclaim_behavior(question, sources):
    question.update(
        category="unsupported", expected_behavior="disclaim", required_facts=[],
        unsupported_reason="The copilot cannot certify compliance.",
        needs_legal_disclaimer=True,
    )
    assert validate_question_annotation(question, sources) is None


def test_disclaim_requires_the_additional_legal_notice(question, sources):
    question.update(
        category="unsupported", expected_behavior="disclaim", required_facts=[],
        unsupported_reason="The copilot cannot certify compliance.",
    )
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


@pytest.mark.parametrize(
    "category, behavior",
    [
        ("answerable", "abstain"), ("answerable", "partial_answer"),
        ("multi-document", "answer_with_caveats"),
        ("ambiguous", "answer_with_citations"),
        ("unsupported", "answer_with_citations"),
        ("out-of-domain", "disclaim"),
    ],
)
def test_category_and_expected_behavior_must_agree(question, sources, category, behavior):
    question.update(category=category, expected_behavior=behavior)
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


@pytest.mark.parametrize("reason", [None, "", " \n", 1, []])
def test_unsupported_annotations_need_an_explanation(question, sources, reason):
    question.update(
        category="unsupported", expected_behavior="abstain", required_facts=[],
        unsupported_reason=reason,
    )
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


def test_complete_answer_has_no_unsupported_reason(question, sources):
    question["unsupported_reason"] = "A limitation contradicting completeness."
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


@pytest.mark.parametrize("invalid", [None, "deadline", [""], [" \t"], [1], [[]]])
def test_unsupported_parts_is_a_list_of_nonblank_strings(question, sources, invalid):
    question.update(
        category="ambiguous", expected_behavior="partial_answer",
        unsupported_reason="The requested deadline is missing.", unsupported_parts=invalid,
    )
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


@pytest.mark.parametrize(
    "category, behavior", [("answerable", "answer_with_citations"), ("ambiguous", "answer_with_caveats")],
)
def test_unsupported_parts_are_reserved_for_partial_answers(question, sources, category, behavior):
    question.update(
        category=category, expected_behavior=behavior,
        unsupported_parts=["The requested deadline."],
        unsupported_reason=None if category == "answerable" else "Context is missing.",
    )
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


@pytest.mark.parametrize("field", ["adversarial", "needs_legal_disclaimer"])
@pytest.mark.parametrize("invalid", [None, 0, 1, "false", []])
def test_flags_are_actual_booleans(question, sources, field, invalid):
    question[field] = invalid
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


def test_adversarial_is_a_cross_cutting_flag(question, sources):
    question["adversarial"] = True
    assert validate_question_annotation(question, sources) is None


def test_legal_notice_can_accompany_a_supported_answer(question, sources):
    question["needs_legal_disclaimer"] = True
    assert validate_question_annotation(question, sources) is None


@pytest.mark.parametrize(
    "field", ["required_facts", "unsupported_reason", "unsupported_parts", "adversarial", "needs_legal_disclaimer"],
)
def test_requires_all_annotation_fields(question, sources, field):
    del question[field]
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


def test_rejects_unknown_annotation_fields(question, sources):
    question["unsupported_reasn"] = "Misspelled field."
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


@pytest.mark.parametrize("field", ["language", "category", "expected_behavior"])
def test_malformed_basic_fields_raise_value_error(question, sources, field):
    question[field] = []
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)


def test_delegates_to_the_existing_evidence_integrity_check(question, sources):
    question["required_facts"][0]["evidence"][0]["quote"] = "Invented quote."
    with pytest.raises(ValueError):
        validate_question_annotation(question, sources)
