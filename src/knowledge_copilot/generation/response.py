import json

from openai.types.responses import Response as OpenAIResponse

from knowledge_copilot.generation.quote_alignment import prepare_answer_evidence
from knowledge_copilot.generation.validation import validate_answer


class GenerationResponseError(RuntimeError):
    pass


def _decode_generation_response(response: OpenAIResponse):
    """Decode the strict JSON answer carried by a provider response.

    Check the status and the structure of the response, reject refusals,
    tools and unexpected blocks, and decode the single output_text block as
    strict JSON, without duplicate keys nor non-standard constants.

    Args:
        response: The response returned by the provider.

    Returns:
        The deserialized answer, before any validation against the passages.

    Raises:
        GenerationResponseError: If the response status or structure is
            invalid, if it carries a refusal, a tool output, or an
            unexpected block, or if its output_text is not strictly valid
            JSON.
    """
    if getattr(response, "status", None) != "completed":
        raise GenerationResponseError(
            "Generation response status must be 'completed', "
            f"got {getattr(response, 'status', None)!r}"
        )

    def reject_duplicates(items):
        data = {}
        for key, value in items:
            if key in data:
                raise ValueError(f"Duplicate key detected: {key!r}")
            data[key] = value
        return data

    def reject_non_standard_constants(constant):
        raise ValueError(f"Non-standard JSON constant is not allowed: {constant!r}")

    # Ignore reasoning; require one assistant message and no tool outputs.
    outputs = getattr(response, "output", None)
    if not isinstance(outputs, list):
        raise GenerationResponseError("Generation response output must be a list")

    messages = []
    for output in outputs:
        output_type = getattr(output, "type", None)
        if output_type == "reasoning":
            continue
        if output_type != "message" or getattr(output, "role", None) != "assistant":
            raise GenerationResponseError(
                "Expected an assistant message; tools and other outputs are not allowed"
            )
        messages.append(output)

    if len(messages) != 1:
        raise GenerationResponseError("Expected exactly one assistant message")

    message = messages[0]
    if getattr(message, "status", None) != "completed":
        raise GenerationResponseError("Assistant message status must be 'completed'")

    content = getattr(message, "content", None)
    if not isinstance(content, list):
        raise GenerationResponseError("Assistant message content must be a list")

    # Reject refusals even when valid text is also present.
    if any(getattr(item, "type", None) == "refusal" for item in content):
        raise GenerationResponseError("Generation response contains a refusal")

    if len(content) != 1 or getattr(content[0], "type", None) != "output_text":
        raise GenerationResponseError("Expected exactly one output_text block")

    # Require strict JSON without duplicate keys or non-standard constants.
    text = getattr(content[0], "text", None)
    if not isinstance(text, str) or not text.strip():
        raise GenerationResponseError(
            "Generation response output_text must be a non-empty string"
        )

    try:
        answer = json.loads(
            text,
            object_pairs_hook=reject_duplicates,
            parse_constant=reject_non_standard_constants,
        )
    except ValueError as err:
        raise GenerationResponseError(
            f"Generation response output_text is not strictly valid JSON: {err}"
        ) from err

    return answer


def parse_generation_response(response: OpenAIResponse, passages, *, language) -> dict:
    """Parse strict JSON from a completed, tool-free assistant response.

    Validate the answer against the supplied passages and language before
    returning it. Raise GenerationResponseError for invalid response structure,
    refusals, or invalid JSON; answer validation errors propagate unchanged.

    Args:
        response: The response returned by the provider.
        passages: Reiterable collection of passage mappings with unique
            citation_id values and source text in the text field.
        language: Requested answer language, either "en" or "fr".

    Returns:
        The validated answer with its seven fields.

    Raises:
        GenerationResponseError: If the response status or structure is
            invalid, if it carries a refusal, a tool output, or an
            unexpected block, or if its output_text is not strictly valid
            JSON.
        AnswerValidationError: If the answer does not pass the full answer
            validation.
    """
    answer = _decode_generation_response(response)

    validate_answer(answer=answer, passages=passages, language=language)
    return answer


def prepare_generation_response(response, passages, *, language) -> dict:
    """Prepare a decoded response with the quotes aligned to the passages.

    Decode the response as strict JSON, then align every quote of the answer
    to the excerpt of the passage named by its citation ID, and validate the
    prepared answer against the supplied passages and language.

    Args:
        response: The response returned by the provider.
        passages: Reiterable collection of passage mappings with unique
            citation_id values and source text in the text field.
        language: Requested answer language, either "en" or "fr".

    Returns:
        A dict with the prepared and validated answer under the ``answer``
        key, and the list of the applied adjustments under the
        ``quote_alignments`` key.

    Raises:
        GenerationResponseError: If the response status or structure is
            invalid, if it carries a refusal, a tool output, or an
            unexpected block, or if its output_text is not strictly valid
            JSON.
        AnswerValidationError: If the answer structure is malformed, if a
            citation ID does not exist in the passages, or if the prepared
            answer does not pass the full answer validation.
        QuoteAlignmentError: If a quote cannot be aligned to exactly one
            excerpt of the passage named by its citation ID.
    """
    answer = _decode_generation_response(response)

    return prepare_answer_evidence(answer, passages, language=language)
