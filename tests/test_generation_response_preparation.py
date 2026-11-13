"""The response preparation path keeps strict decoding and audits alignment."""

import json
from copy import deepcopy
from types import SimpleNamespace

import pytest

from knowledge_copilot.generation.quote_alignment import QuoteAlignmentError
from knowledge_copilot.generation.response import (
    GenerationResponseError,
    parse_generation_response,
    prepare_generation_response,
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
            "text": "The controller shall inform the data \nsubject of the destination State.",
        }
    ]


@pytest.fixture
def answer():
    return {
        "status": "complete",
        "language": "en",
        "claims": [
            {
                "text": "The controller identifies the destination State.",
                "evidence": [
                    {"citation_id": "S1", "quote": "inform the \ndata subject"}
                ],
            }
        ],
        "unsupported_parts": [],
        "caveats": [],
        "abstention_reason": None,
        "needs_legal_disclaimer": False,
    }


@pytest.fixture
def response(answer):
    return SimpleNamespace(
        status="completed",
        output=[
            SimpleNamespace(
                type="message",
                role="assistant",
                status="completed",
                content=[SimpleNamespace(type="output_text", text=json.dumps(answer))],
            )
        ],
    )


def test_prepares_a_response_and_preserves_the_raw_sdk_object(
    response, passages, answer
):
    before = deepcopy((response, passages, answer))
    result = prepare_generation_response(response, passages, language="en")
    expected = deepcopy(answer)
    expected["claims"][0]["evidence"][0]["quote"] = "inform the data \nsubject"
    assert result == {
        "answer": expected,
        "quote_alignments": [
            {
                "claim_index": 0,
                "evidence_index": 0,
                "citation_id": "S1",
                "original_quote": "inform the \ndata subject",
                "aligned_quote": "inform the data \nsubject",
                "method": "whitespace",
            }
        ],
    }
    assert validate_answer(result["answer"], passages, language="en") is None
    assert (response, passages, answer) == before


def test_the_original_strict_parser_still_rejects_a_nonliteral_quote(
    response, passages
):
    with pytest.raises(AnswerValidationError):
        parse_generation_response(response, passages, language="en")
    assert prepare_generation_response(response, passages, language="en")[
        "quote_alignments"
    ]


def test_literal_quotes_need_no_alignment_record(response, passages, answer):
    answer["claims"][0]["evidence"][0]["quote"] = "destination State"
    response.output[0].content[0].text = json.dumps(answer)
    assert prepare_generation_response(response, passages, language="en") == {
        "answer": answer,
        "quote_alignments": [],
    }


@pytest.mark.parametrize(
    "case",
    [
        "incomplete",
        "refusal",
        "tool",
        "two_messages",
        "wrong_role",
        "unfinished_message",
        "no_content",
        "two_text_blocks",
        "unknown_content",
        "nonlist_output",
    ],
)
def test_preparation_preserves_the_response_structure_checks(response, passages, case):
    message = response.output[0]
    if case == "incomplete":
        response.status = "incomplete"
    elif case == "refusal":
        message.content.append(
            SimpleNamespace(type="refusal", refusal="Synthetic refusal")
        )
    elif case == "tool":
        response.output.append(SimpleNamespace(type="function_call"))
    elif case == "two_messages":
        response.output.append(deepcopy(message))
    elif case == "wrong_role":
        message.role = "user"
    elif case == "unfinished_message":
        message.status = "incomplete"
    elif case == "no_content":
        message.content = []
    elif case == "two_text_blocks":
        message.content.append(deepcopy(message.content[0]))
    elif case == "unknown_content":
        message.content[0].type = "unknown"
    elif case == "nonlist_output":
        response.output = None
    with pytest.raises(GenerationResponseError):
        prepare_generation_response(response, passages, language="en")


@pytest.mark.parametrize(
    "text",
    [
        "{",
        "```json\n{}\n```",
        "{} {}",
        '{"status":"complete","status":"complete"}',
        '{"claims":[{"text":"one","text":"two"}]}',
        '{"caveats":[NaN]}',
    ],
)
def test_preparation_preserves_strict_json_decoding(response, passages, text):
    response.output[0].content[0].text = text
    with pytest.raises(GenerationResponseError):
        prepare_generation_response(response, passages, language="en")


@pytest.mark.parametrize(
    "quote", ["inform the data processor", "Inform the data subject"]
)
def test_preparation_rejects_substantive_quote_changes(
    response, passages, answer, quote
):
    answer["claims"][0]["evidence"][0]["quote"] = quote
    response.output[0].content[0].text = json.dumps(answer)
    with pytest.raises(QuoteAlignmentError):
        prepare_generation_response(response, passages, language="en")


def test_preparation_rejects_unknown_citation_ids(response, passages, answer):
    answer["claims"][0]["evidence"][0]["citation_id"] = "S99"
    response.output[0].content[0].text = json.dumps(answer)
    with pytest.raises(AnswerValidationError):
        prepare_generation_response(response, passages, language="en")


def test_preparation_still_checks_status_after_alignment(response, passages, answer):
    answer["status"] = "partial"
    response.output[0].content[0].text = json.dumps(answer)
    with pytest.raises(AnswerValidationError):
        prepare_generation_response(response, passages, language="en")


def test_preparation_accepts_a_valid_abstention(response, answer):
    answer.update(
        status="abstention",
        claims=[],
        abstention_reason="The consulted passages provide insufficient evidence.",
    )
    response.output[0].content[0].text = json.dumps(answer)
    assert prepare_generation_response(response, [], language="en") == {
        "answer": answer,
        "quote_alignments": [],
    }


def test_preparation_does_not_print_diagnostics(response, passages, capsys):
    prepare_generation_response(response, passages, language="en")
    assert capsys.readouterr() == ("", "")


def test_preparation_records_apostrophe_alignment_and_keeps_source_literal(
    response, passages, answer
):
    passages[0]["text"] = "Les personnes sont informées de l'utilisation de leurs données."
    answer["language"] = "fr"
    answer["claims"][0]["text"] = "Les personnes sont informées de l'usage des données."
    answer["claims"][0]["evidence"][0]["quote"] = (
        "informées de l’utilisation de leurs données"
    )
    response.output[0].content[0].text = json.dumps(answer, ensure_ascii=False)

    prepared = prepare_generation_response(response, passages, language="fr")

    assert prepared["answer"]["claims"][0]["evidence"][0]["quote"] == (
        "informées de l'utilisation de leurs données"
    )
    assert prepared["quote_alignments"] == [
        {
            "claim_index": 0,
            "evidence_index": 0,
            "citation_id": "S1",
            "original_quote": "informées de l’utilisation de leurs données",
            "aligned_quote": "informées de l'utilisation de leurs données",
            "method": "whitespace+apostrophe",
        }
    ]
    assert validate_answer(prepared["answer"], passages, language="fr") is None
