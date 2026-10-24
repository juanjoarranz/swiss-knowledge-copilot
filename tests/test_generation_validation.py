"""Offline answer-validation contract for Build 11 exercise 4.

Real citation construction connects synthetic Source Units to the passages.
The validator checks structure, state consistency and literal traceability;
it does not judge factual entailment, completeness or natural-language fluency.
"""

from copy import deepcopy
from dataclasses import replace

import pytest

from knowledge_copilot.corpus.schema import SourceUnit
from knowledge_copilot.generation.evidence import build_cited_passages
from knowledge_copilot.generation.validation import (
    AnswerValidationError,
    validate_answer,
)


@pytest.fixture
def passages():
    source = SourceUnit(
        unit_id="demo.en#section-1",
        locator="demo#section-1",
        text="\nTeams receive training.\n",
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
        source_version="2025",
        source_date_kind="versioned",
        source_date_value="2025",
        source_date_precision="year",
        pdf_page_start=4,
        pdf_page_end=6,
    )
    other = replace(
        source,
        unit_id="other.fr#section-1",
        locator="other#section-1",
        doc_id="other",
        language="fr",
        text="\nLes équipes suivent une formation.\n",
        raw_file="other.fr.pdf",
        raw_sha256="b" * 64,
        canonical_url="https://example.org/fr/other.pdf",
        authority="official",
    )
    sources = {item.unit_id: item for item in (source, other)}
    rows = [
        {
            "retrieval_id": f"{item.unit_id}|a:whole:v1",
            "source_unit_id": item.unit_id,
            "doc_id": item.doc_id,
            "language": item.language,
            "locator": item.locator,
            "text": item.text,
            "char_start": 0,
            "char_end": len(item.text),
        }
        for item in (source, other)
    ]
    return build_cited_passages(rows, sources)


@pytest.fixture
def answer():
    return {
        "status": "complete",
        "language": "en",
        "claims": [{
            "text": "Teams receive training.",
            "evidence": [{"citation_id": "S1", "quote": "Teams receive training."}],
        }],
        "unsupported_parts": [],
        "caveats": [],
        "abstention_reason": None,
        "needs_legal_disclaimer": False,
    }


def abstention():
    return {
        "status": "abstention",
        "language": "en",
        "claims": [],
        "unsupported_parts": ["The requested retention period."],
        "caveats": [],
        "abstention_reason": "The consulted passages do not substantiate an answer.",
        "needs_legal_disclaimer": False,
    }


def test_validation_error_is_a_value_error():
    assert issubclass(AnswerValidationError, ValueError)


def test_accepts_a_complete_answer_and_returns_none(answer, passages):
    assert validate_answer(answer, passages, language="en") is None


def test_accepts_a_partial_answer_with_supported_claims_and_explicit_gaps(answer, passages):
    answer.update(status="partial", unsupported_parts=["How often training is repeated."])
    assert validate_answer(answer, passages, language="en") is None


@pytest.mark.parametrize("empty_context", [False, True])
def test_abstention_can_have_empty_or_nonempty_consulted_context(passages, empty_context):
    context = [] if empty_context else passages
    assert validate_answer(abstention(), context, language="en") is None


def test_french_answer_and_french_quote_are_accepted(answer, passages):
    answer["language"] = "fr"
    answer["claims"] = [{
        "text": "Les équipes suivent une formation.",
        "evidence": [{"citation_id": "S2", "quote": "Les équipes suivent une formation."}],
    }]
    assert validate_answer(answer, passages, language="fr") is None


def test_english_answer_may_cite_a_french_source(answer, passages):
    answer["claims"][0]["evidence"] = [{
        "citation_id": "S2", "quote": "Les équipes suivent une formation.",
    }]
    assert validate_answer(answer, passages, language="en") is None


def test_one_claim_can_cite_multiple_documents(answer, passages):
    answer["claims"][0]["text"] = "Both supplied documents describe training."
    answer["claims"][0]["evidence"].append({
        "citation_id": "S2", "quote": "Les équipes suivent une formation.",
    })
    assert validate_answer(answer, passages, language="en") is None


def test_accepts_scope_caveats_and_a_legal_disclaimer_flag(answer, passages):
    answer["caveats"] = ["This answer is limited to the consulted passages."]
    answer["needs_legal_disclaimer"] = True
    assert validate_answer(answer, passages, language="en") is None


def test_literal_traceability_does_not_establish_logical_entailment(answer, passages):
    # The real quote does not establish the added frequency or obligation.
    # Human-reviewed evaluation must catch this semantic error.
    answer["claims"][0]["text"] = "Every organization must retrain all staff weekly."
    assert validate_answer(answer, passages, language="en") is None


def test_success_does_not_modify_answer_or_citation_metadata(answer, passages):
    before_answer = deepcopy(answer)
    before_passages = deepcopy(passages)
    validate_answer(answer, passages, language="en")
    assert answer == before_answer
    assert passages == before_passages


@pytest.mark.parametrize("value", [None, [], "{}", True, 123])
def test_answer_must_be_an_object(passages, value):
    with pytest.raises(AnswerValidationError):
        validate_answer(value, passages, language="en")


@pytest.mark.parametrize(
    "field",
    ["status", "language", "claims", "unsupported_parts", "caveats",
     "abstention_reason", "needs_legal_disclaimer"],
)
def test_all_seven_output_fields_are_required(answer, passages, field):
    del answer[field]
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


def test_unexpected_top_level_fields_are_rejected(answer, passages):
    answer["answer"] = "An uncited alternative answer."
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize("status", ["answered", "COMPLETE", "", None, True, []])
def test_status_must_be_one_of_the_declared_values(answer, passages, status):
    answer["status"] = status
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize("language", ["fr", "es", "", None, True, []])
def test_output_language_must_match_requested_language(answer, passages, language):
    answer["language"] = language
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize("value", [0, 1, "false", None, []])
def test_disclaimer_flag_must_be_a_real_boolean(answer, passages, value):
    answer["needs_legal_disclaimer"] = value
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize("value", [None, {}, "claims", True])
def test_claims_must_be_a_list(answer, passages, value):
    answer["claims"] = value
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize("value", [None, "claim", [], {}, {"text": "Only text"}])
def test_each_claim_must_have_exactly_text_and_evidence(answer, passages, value):
    answer["claims"] = [value]
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


def test_claims_cannot_smuggle_extra_factual_fields(answer, passages):
    answer["claims"][0]["uncited_detail"] = "Training is required every week."
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize("value", ["", " \n\t", None, True, 123])
def test_claim_text_must_have_content(answer, passages, value):
    answer["claims"][0]["text"] = value
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize("value", [[], None, {}, "S1", True])
def test_each_claim_requires_a_nonempty_evidence_list(answer, passages, value):
    answer["claims"][0]["evidence"] = value
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize(
    "value",
    [None, "S1", [], {}, {"citation_id": "S1"}, {"quote": "Teams receive training."}],
)
def test_evidence_requires_exactly_a_citation_id_and_quote(answer, passages, value):
    answer["claims"][0]["evidence"] = [value]
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize("field", ["canonical_url", "locator", "pdf_page_start"])
def test_model_cannot_supply_its_own_reference_metadata(answer, passages, field):
    answer["claims"][0]["evidence"][0][field] = "invented"
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize("citation_id", ["S999", "", "  ", None, True, 123, []])
def test_citation_ids_must_be_valid_strings_and_refer_to_supplied_passages(
    answer, passages, citation_id,
):
    answer["claims"][0]["evidence"][0]["citation_id"] = citation_id
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


def test_source_or_retrieval_id_cannot_replace_the_local_citation_id(answer, passages):
    answer["claims"][0]["evidence"][0]["citation_id"] = passages[0]["source_unit_id"]
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize(
    "quote",
    ["", " \n\t", None, True, 123, "Teams receive annual training.",
     "teams receive training.", "Teams receive training. ", "Teams ... training."],
)
def test_quotes_must_be_nonempty_verbatim_substrings(answer, passages, quote):
    answer["claims"][0]["evidence"][0]["quote"] = quote
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


def test_quote_must_exist_in_the_referenced_passage_not_just_any_passage(answer, passages):
    answer["claims"][0]["evidence"][0]["quote"] = "Les équipes suivent une formation."
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


def test_failure_is_not_silently_rewritten_as_abstention(answer, passages):
    answer["claims"][0]["evidence"][0]["citation_id"] = "S999"
    before = deepcopy(answer)
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")
    assert answer == before


@pytest.mark.parametrize("field", ["unsupported_parts", "caveats"])
@pytest.mark.parametrize("value", [None, "text", {}, True, [""], ["  "], [123]])
def test_gaps_and_caveats_are_lists_of_nonempty_strings(answer, passages, field, value):
    answer[field] = value
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize(
    "patch",
    [
        {"claims": []},
        {"unsupported_parts": ["A missing requested part."]},
        {"abstention_reason": "Insufficient consulted evidence."},
        {"abstention_reason": ""},
        {"abstention_reason": False},
    ],
)
def test_complete_state_requires_claims_no_gaps_and_null_reason(answer, passages, patch):
    answer.update(patch)
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize(
    "patch",
    [
        {"claims": []},
        {"unsupported_parts": []},
        {"abstention_reason": "Some support is missing."},
    ],
)
def test_partial_state_requires_claims_gaps_and_null_reason(answer, passages, patch):
    answer.update(status="partial", unsupported_parts=["The training frequency."])
    answer.update(patch)
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, passages, language="en")


@pytest.mark.parametrize("reason", [None, "", " \n\t", False, 123, []])
def test_abstention_requires_a_nonempty_reason(passages, reason):
    result = abstention()
    result["abstention_reason"] = reason
    with pytest.raises(AnswerValidationError):
        validate_answer(result, passages, language="en")


def test_abstention_cannot_contain_supported_claims(answer, passages):
    result = abstention()
    result["claims"] = answer["claims"]
    with pytest.raises(AnswerValidationError):
        validate_answer(result, passages, language="en")


def test_an_answer_cannot_cite_passages_that_were_not_supplied(answer):
    with pytest.raises(AnswerValidationError):
        validate_answer(answer, [], language="en")


def test_duplicate_context_citation_ids_are_rejected_as_ambiguous(answer, passages):
    duplicate = dict(passages[1], citation_id="S1")
    with pytest.raises(ValueError):
        validate_answer(answer, [passages[0], duplicate], language="en")


@pytest.mark.parametrize("language", ["es", "EN", "", None, True])
def test_requested_language_must_be_supported(answer, passages, language):
    with pytest.raises(ValueError):
        validate_answer(answer, passages, language=language)


@pytest.mark.parametrize("unvalidated_answer", [None, {}, [], True, {"language": "en"}])
def test_invalid_requested_language_is_reported_without_reading_the_answer(
    passages, unvalidated_answer,
):
    with pytest.raises(ValueError, match="es"):
        validate_answer(unvalidated_answer, passages, language="es")
