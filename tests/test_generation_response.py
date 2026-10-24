"""Offline boundary between Responses output and a validated auditable answer."""

import json
from copy import deepcopy
from types import SimpleNamespace

import pytest

from knowledge_copilot.generation.response import (
    GenerationResponseError,
    parse_generation_response,
)
from knowledge_copilot.generation.validation import AnswerValidationError


@pytest.fixture
def passages():
    return [{"citation_id": "S1", "text": "Les données doivent être protégées."}]


@pytest.fixture
def answer():
    return {
        "status": "complete",
        "language": "en",
        "claims": [{
            "text": "The passage requires data protection.",
            "evidence": [{"citation_id": "S1", "quote": "doivent être protégées"}],
        }],
        "unsupported_parts": [],
        "caveats": [],
        "abstention_reason": None,
        "needs_legal_disclaimer": False,
    }


def make_response(text):
    return SimpleNamespace(
        status="completed",
        output=[SimpleNamespace(
            type="message", role="assistant", status="completed",
            content=[SimpleNamespace(type="output_text", text=text)],
        )],
    )


def test_response_error_is_operational():
    assert issubclass(GenerationResponseError, RuntimeError)


@pytest.mark.parametrize("language", ["en", "fr"])
def test_returns_a_validated_answer_in_the_requested_language(answer, passages, language):
    answer["language"] = language
    if language == "fr":
        answer["claims"][0]["text"] = "Le passage exige la protection des données."
    response = make_response(json.dumps(answer, ensure_ascii=False))
    assert parse_generation_response(response, passages, language=language) == answer


def test_accepts_a_partial_answer_with_explicit_gaps(answer, passages):
    answer["status"] = "partial"
    answer["unsupported_parts"] = ["The passages do not specify a deadline."]
    assert parse_generation_response(
        make_response(json.dumps(answer)), passages, language="en",
    ) == answer


def test_accepts_a_supported_abstention_state_without_passages(answer):
    answer.update(
        status="abstention", claims=[],
        abstention_reason="The consulted passages provide no supporting evidence.",
    )
    assert parse_generation_response(
        make_response(json.dumps(answer)), [], language="en",
    ) == answer


def test_reasoning_items_are_not_mistaken_for_answer_text(answer, passages):
    response = make_response(json.dumps(answer))
    response.output.insert(0, SimpleNamespace(type="reasoning", summary=[]))
    assert parse_generation_response(response, passages, language="en") == answer


def test_standard_json_surrounding_whitespace_is_accepted(answer, passages):
    response = make_response(" \n\t" + json.dumps(answer) + "\n ")
    assert parse_generation_response(response, passages, language="en") == answer


def test_parsing_preserves_the_response_and_passage_metadata(answer, passages):
    passages[0]["title"] = "Original title"
    response = make_response(json.dumps(answer))
    before_response = deepcopy(response)
    before_passages = deepcopy(passages)
    result = parse_generation_response(response, passages, language="en")
    assert response == before_response
    assert passages == before_passages
    assert result == answer


@pytest.mark.parametrize(
    "status", ["incomplete", "failed", "cancelled", "queued", "in_progress", None],
)
def test_noncompleted_response_cannot_be_parsed_as_a_success(answer, passages, status):
    response = make_response(json.dumps(answer))
    response.status = status
    with pytest.raises(GenerationResponseError):
        parse_generation_response(response, passages, language="en")


@pytest.mark.parametrize("include_text", [False, True])
def test_refusal_is_an_operational_failure_even_if_valid_text_is_present(
    answer, passages, include_text,
):
    response = make_response(json.dumps(answer))
    refusal = SimpleNamespace(type="refusal", refusal="Synthetic provider refusal")
    if include_text:
        response.output[0].content.append(refusal)
    else:
        response.output[0].content = [refusal]
    # A convenient aggregate must not hide a refusal in the structured output.
    response.output_text = json.dumps(answer)
    with pytest.raises(GenerationResponseError):
        parse_generation_response(response, passages, language="en")


@pytest.mark.parametrize(
    "case",
    ["no_output", "two_messages", "wrong_role", "unfinished_message",
     "no_content", "unknown_content", "unexpected_tool_call", "two_text_blocks"],
)
def test_unexpected_output_structure_is_rejected(answer, passages, case):
    response = make_response(json.dumps(answer))
    message = response.output[0]
    if case == "no_output":
        response.output = []
    elif case == "two_messages":
        response.output.append(deepcopy(message))
    elif case == "wrong_role":
        message.role = "user"
    elif case == "unfinished_message":
        message.status = "incomplete"
    elif case == "no_content":
        message.content = []
    elif case == "unknown_content":
        message.content = [SimpleNamespace(type="unexpected")]
    elif case == "unexpected_tool_call":
        response.output.append(SimpleNamespace(type="function_call"))
    elif case == "two_text_blocks":
        message.content.append(deepcopy(message.content[0]))
    with pytest.raises(GenerationResponseError):
        parse_generation_response(response, passages, language="en")


@pytest.mark.parametrize("text", [None, "", " \n\t"])
def test_missing_or_blank_text_is_an_operational_failure(passages, text):
    with pytest.raises(GenerationResponseError):
        parse_generation_response(make_response(text), passages, language="en")


@pytest.mark.parametrize(
    "case",
    ["truncated", "markdown_fence", "leading_prose", "trailing_json",
     "nan", "infinity", "negative_infinity", "duplicate_root", "duplicate_nested"],
)
def test_rejects_invalid_or_ambiguous_json_without_repair(answer, passages, case):
    text = json.dumps(answer)
    if case == "truncated":
        text = text[:-1]
    elif case == "markdown_fence":
        text = "```json\n" + text + "\n```"
    elif case == "leading_prose":
        text = "Here is the answer: " + text
    elif case == "trailing_json":
        text += " {}"
    elif case in ("nan", "infinity", "negative_infinity"):
        constant = {"nan": "NaN", "infinity": "Infinity", "negative_infinity": "-Infinity"}[case]
        text = text.replace('"caveats": []', '"caveats": [' + constant + ']')
    elif case == "duplicate_root":
        text = text.replace('"status": "complete"', '"status": "complete", "status": "complete"')
    elif case == "duplicate_nested":
        text = text.replace('"citation_id": "S1"', '"citation_id": "S1", "citation_id": "S1"')
    with pytest.raises(GenerationResponseError):
        parse_generation_response(make_response(text), passages, language="en")


@pytest.mark.parametrize("value", [[], None, 42, "hello", True])
def test_valid_json_with_a_nonobject_root_fails_answer_validation(passages, value):
    with pytest.raises(AnswerValidationError):
        parse_generation_response(make_response(json.dumps(value)), passages, language="en")


@pytest.mark.parametrize(
    "case", ["unknown_citation", "invented_quote", "wrong_language", "inconsistent_status", "missing_field"],
)
def test_existing_answer_validation_errors_propagate(answer, passages, case):
    if case == "unknown_citation":
        answer["claims"][0]["evidence"][0]["citation_id"] = "S99"
    elif case == "invented_quote":
        answer["claims"][0]["evidence"][0]["quote"] = "A nonexistent quotation"
    elif case == "wrong_language":
        answer["language"] = "fr"
    elif case == "inconsistent_status":
        answer["unsupported_parts"] = ["Unsupported deadline"]
    elif case == "missing_field":
        del answer["needs_legal_disclaimer"]
    with pytest.raises(AnswerValidationError):
        parse_generation_response(make_response(json.dumps(answer)), passages, language="en")


def test_invalid_requested_language_remains_a_configuration_error(answer, passages):
    with pytest.raises(ValueError, match="language"):
        parse_generation_response(make_response(json.dumps(answer)), passages, language="de")


@pytest.fixture
def wrapped_evidence(answer):
    """Minimise the line-wrap mismatch observed in the seed-001 capture."""
    passages = [{
        "citation_id": "S1",
        "text": (
            "If the personal data are disclosed abroad, the controller shall also "
            "inform the data \nsubject of the State or the international body"
        ),
    }]
    answer["claims"][0]["text"] = (
        "When personal data are disclosed abroad, the controller must identify "
        "the destination State or international body."
    )
    return answer, passages


def test_reflowing_a_quote_line_break_is_rejected_without_repair(wrapped_evidence):
    answer, passages = wrapped_evidence
    quote = "inform the \ndata subject of the State or the international body"
    answer["claims"][0]["evidence"][0]["quote"] = quote
    assert " ".join(quote.split()) in " ".join(passages[0]["text"].split())
    response = make_response(json.dumps(answer))
    before = deepcopy((response, passages))

    with pytest.raises(AnswerValidationError, match=r"claims\[0\]\.evidence\[0\]\.quote"):
        parse_generation_response(response, passages, language="en")

    assert (response, passages) == before


def test_separate_short_verbatim_quotes_are_accepted(wrapped_evidence):
    answer, passages = wrapped_evidence
    answer["claims"][0]["evidence"] = [
        {"citation_id": "S1", "quote": "If the personal data are disclosed abroad,"},
        {"citation_id": "S1", "quote": "subject of the State or the international body"},
    ]
    assert parse_generation_response(
        make_response(json.dumps(answer)), passages, language="en",
    ) == answer


def test_a_multiline_quote_is_accepted_when_its_characters_are_exact(wrapped_evidence):
    answer, passages = wrapped_evidence
    answer["claims"][0]["evidence"][0]["quote"] = (
        "inform the data \nsubject of the State or the international body"
    )
    assert parse_generation_response(
        make_response(json.dumps(answer)), passages, language="en",
    ) == answer
