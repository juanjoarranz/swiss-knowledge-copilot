"""Prepare auditable quotes without changing the raw answer or source passages."""

from copy import deepcopy

import pytest

from knowledge_copilot.generation.quote_alignment import (
    QuoteAlignmentError,
    prepare_answer_evidence,
)
from knowledge_copilot.generation.validation import (
    AnswerValidationError,
    validate_answer,
)


@pytest.fixture
def passages():
    return [
        {
            "citation_id": "S1",
            "text": (
                "The controller provides its identity.\n"
                "It shall inform the data \nsubject of the State or international body."
            ),
            "locator": "demo#one",
        },
        {
            "citation_id": "S2",
            "text": "Les données sont protégées.",
            "locator": "demo#two",
        },
    ]


@pytest.fixture
def answer():
    return {
        "status": "complete",
        "language": "en",
        "claims": [
            {
                "text": "The controller provides its identity.",
                "evidence": [{"citation_id": "S1", "quote": "its identity"}],
            },
            {
                "text": "The controller identifies the destination State or body.",
                "evidence": [
                    {"citation_id": "S1", "quote": "State or international body"},
                    {"citation_id": "S1", "quote": "inform the \ndata subject"},
                ],
            },
        ],
        "unsupported_parts": [],
        "caveats": [],
        "abstention_reason": None,
        "needs_legal_disclaimer": False,
    }


def expected_adjustment():
    return {
        "claim_index": 1,
        "evidence_index": 1,
        "citation_id": "S1",
        "original_quote": "inform the \ndata subject",
        "aligned_quote": "inform the data \nsubject",
        "method": "whitespace",
    }


def test_returns_a_strictly_validated_copy_and_the_exact_adjustment(answer, passages):
    before = deepcopy((answer, passages))
    result = prepare_answer_evidence(answer, passages, language="en")
    expected = deepcopy(answer)
    expected["claims"][1]["evidence"][1]["quote"] = "inform the data \nsubject"
    assert result == {"answer": expected, "quote_alignments": [expected_adjustment()]}
    assert validate_answer(result["answer"], passages, language="en") is None
    assert (answer, passages) == before
    result["answer"]["claims"][0]["text"] = "Changed returned copy"
    assert (answer, passages) == before


def test_an_already_literal_answer_has_no_adjustment_records(answer, passages):
    answer["claims"][1]["evidence"][1]["quote"] = "inform the data \nsubject"
    result = prepare_answer_evidence(answer, passages, language="en")
    assert result == {"answer": answer, "quote_alignments": []}


def test_multiple_adjustments_keep_claim_and_evidence_order(answer, passages):
    answer["claims"][0]["evidence"][0]["quote"] = "its\nidentity"
    result = prepare_answer_evidence(answer, passages, language="en")
    assert result["quote_alignments"] == [
        {
            "claim_index": 0,
            "evidence_index": 0,
            "citation_id": "S1",
            "original_quote": "its\nidentity",
            "aligned_quote": "its identity",
            "method": "whitespace",
        },
        expected_adjustment(),
    ]


def test_line_wrapped_pdf_word_is_recorded_as_an_alignment(answer, passages):
    passages[0]["text"] = "An ex-\nception applies under Article 17."
    answer["claims"] = [
        {
            "text": "An exception applies.",
            "evidence": [
                {"citation_id": "S1", "quote": "An exception applies under Article 17."}
            ],
        }
    ]

    prepared = prepare_answer_evidence(answer, passages, language="en")

    assert prepared["answer"]["claims"][0]["evidence"][0]["quote"] == (
        "An ex-\nception applies under Article 17."
    )
    assert prepared["quote_alignments"][0]["method"] == (
        "whitespace+apostrophe+line-wrap"
    )


def test_pdf_kerning_space_is_recorded_as_an_alignment(answer, passages):
    passages[0]["text"] = (
        "4 Lorsque des données personnelles sont communiquées à l’étranger, "
        "il communique \négalement à la per sonne concernée le nom de l’État."
    )
    answer["language"] = "fr"
    answer["claims"] = [
        {
            "text": "En cas de communication à l’étranger, le nom de l’État doit être indiqué.",
            "evidence": [
                {
                    "citation_id": "S1",
                    "quote": (
                        "Lorsque des données personnelles sont communiquées à l’étranger, "
                        "il communique également à la personne concernée le nom de l’État."
                    ),
                }
            ],
        }
    ]

    prepared = prepare_answer_evidence(answer, passages, language="fr")

    assert prepared["answer"]["claims"][0]["evidence"][0]["quote"] == (
        "Lorsque des données personnelles sont communiquées à l’étranger, "
        "il communique \négalement à la per sonne concernée le nom de l’État."
    )
    assert prepared["quote_alignments"][0]["method"] == (
        "whitespace+apostrophe+line-wrap+kerning-space"
    )


def test_initial_letter_case_adjustment_is_recorded_separately(answer, passages):
    answer["claims"][0]["evidence"][0]["quote"] = (
        "the controller provides its identity."
    )

    prepared = prepare_answer_evidence(answer, passages, language="en")

    assert prepared["answer"]["claims"][0]["evidence"][0]["quote"] == (
        "The controller provides its identity."
    )
    assert prepared["quote_alignments"][0]["method"] == (
        "whitespace+apostrophe+initial-case"
    )


def test_french_evidence_can_support_an_english_answer(answer, passages):
    answer["claims"] = [
        {
            "text": "The data is protected.",
            "evidence": [{"citation_id": "S2", "quote": "données\nsont protégées"}],
        }
    ]
    result = prepare_answer_evidence(answer, passages, language="en")
    assert (
        result["answer"]["claims"][0]["evidence"][0]["quote"]
        == "données sont protégées"
    )
    assert result["answer"]["language"] == "en"


def test_alignment_only_searches_the_passage_named_by_the_citation(answer, passages):
    answer["claims"][1]["evidence"][1]["citation_id"] = "S2"
    with pytest.raises(QuoteAlignmentError):
        prepare_answer_evidence(answer, passages, language="en")


def test_unknown_citation_ids_are_rejected_without_reassignment(answer, passages):
    answer["claims"][1]["evidence"][1]["citation_id"] = "S99"
    with pytest.raises(AnswerValidationError):
        prepare_answer_evidence(answer, passages, language="en")


def test_ambiguous_whitespace_matches_are_rejected(answer, passages):
    passages[0]["text"] += " Also inform the\tdata subject."
    with pytest.raises(QuoteAlignmentError):
        prepare_answer_evidence(answer, passages, language="en")


@pytest.mark.parametrize(
    "quote",
    [
        "inform the data processor",
        "Inform the data subject",
        "inform: the data subject",
    ],
)
def test_substantive_quote_changes_still_fail(answer, passages, quote):
    answer["claims"][1]["evidence"][1]["quote"] = quote
    with pytest.raises(QuoteAlignmentError):
        prepare_answer_evidence(answer, passages, language="en")


def test_a_later_failure_does_not_leave_partial_changes_in_the_input(answer, passages):
    answer["claims"][0]["evidence"][0]["quote"] = "its\nidentity"
    answer["claims"][1]["evidence"][1]["citation_id"] = "S99"
    before = deepcopy((answer, passages))
    with pytest.raises(AnswerValidationError):
        prepare_answer_evidence(answer, passages, language="en")
    assert (answer, passages) == before


def test_alignment_does_not_bypass_status_validation(answer, passages):
    answer["status"] = "partial"
    with pytest.raises(AnswerValidationError):
        prepare_answer_evidence(answer, passages, language="en")


def test_invalid_requested_language_remains_a_configuration_error(answer, passages):
    with pytest.raises(ValueError):
        prepare_answer_evidence(answer, passages, language="de")


def test_duplicate_passage_ids_are_rejected_before_a_source_can_be_chosen(
    answer, passages
):
    passages.append(deepcopy(passages[0]))
    with pytest.raises(ValueError):
        prepare_answer_evidence(answer, passages, language="en")


def test_abstention_without_passages_remains_a_valid_answer(answer):
    answer.update(
        status="abstention",
        claims=[],
        abstention_reason="The consulted passages provide insufficient evidence.",
    )
    assert prepare_answer_evidence(answer, [], language="en") == {
        "answer": answer,
        "quote_alignments": [],
    }


@pytest.mark.parametrize(
    "case",
    ["nonobject", "claims", "claim", "evidence", "reference", "quote"],
)
def test_malformed_answers_raise_answer_validation_errors(answer, passages, case):
    if case == "nonobject":
        answer = None
    elif case == "claims":
        answer["claims"] = None
    elif case == "claim":
        answer["claims"][0] = 42
    elif case == "evidence":
        answer["claims"][0]["evidence"] = None
    elif case == "reference":
        answer["claims"][0]["evidence"][0] = 42
    elif case == "quote":
        answer["claims"][0]["evidence"][0]["quote"] = True
    with pytest.raises(AnswerValidationError):
        prepare_answer_evidence(answer, passages, language="en")


def test_preparation_has_no_console_output(answer, passages, capsys):
    prepare_answer_evidence(answer, passages, language="en")
    assert capsys.readouterr() == ("", "")


def test_the_returned_answer_keeps_its_seven_fields(answer, passages):
    result = prepare_answer_evidence(answer, passages, language="en")
    assert set(result) == {"answer", "quote_alignments"}
    assert set(result["answer"]) == {
        "status",
        "language",
        "claims",
        "unsupported_parts",
        "caveats",
        "abstention_reason",
        "needs_legal_disclaimer",
    }


def test_the_passages_may_be_a_one_shot_iterator(answer, passages):
    result = prepare_answer_evidence(answer, passages=iter(passages), language="en")
    assert len(result["quote_alignments"]) == 1


def test_a_malformed_passage_is_rejected_as_a_value_error(answer, passages):
    passages.append(42)
    with pytest.raises(ValueError):
        prepare_answer_evidence(answer, passages, language="en")


def test_a_passage_without_usable_text_is_rejected(answer, passages):
    passages[0]["text"] = "   "
    with pytest.raises(AnswerValidationError):
        prepare_answer_evidence(answer, passages, language="en")


def test_the_prepared_answer_is_independent_from_the_returned_copy(answer, passages):
    before = deepcopy(answer)
    result = prepare_answer_evidence(answer, passages, language="en")
    # Mutating the returned structures must not touch the input answer.
    result["answer"]["claims"][1]["evidence"][1]["quote"] = "tampered"
    result["quote_alignments"].append({"claim_index": 99})
    assert answer == before
