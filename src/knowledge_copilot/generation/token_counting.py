from knowledge_copilot.utils.validations import validate_nonempty_string


def count_request_input_tokens(client, input_data, *, text_format=None) -> int:
    """Count input tokens for a request using the provider API.

    Args:
        client: Client with the Responses input-token counting endpoint.
        input_data: Non-empty input text or a non-empty list of messages.
        text_format: Optional structured-output format specification.

    Returns:
        The positive input-token count reported by the provider.

    Raises:
        ValueError: If the input is empty or incompatible with ``text_format``.
        RuntimeError: If the provider returns an unexpected object or an
            invalid token count.
    """

    if not (
        (isinstance(input_data, str) and input_data.strip())
        or (isinstance(input_data, list) and input_data)
    ):
        raise ValueError(
            "input_data must be a non-empty string or a non-empty list of messages"
        )

    if text_format is not None and not isinstance(text_format, dict):
        raise ValueError("text_format must be a dictionary when provided")

    optional_args = {}
    if text_format is not None:
        optional_args["text"] = {"format": text_format}

    response = client.responses.input_tokens.count(
        model="gpt-6-luna",
        input=input_data,
        reasoning={"effort": "none"},
        truncation="disabled",
        **optional_args,
    )

    if getattr(response, "object", None) != "response.input_tokens":
        raise RuntimeError(
            "Unexpected provider response object: expected "
            f"'response.input_tokens', got {getattr(response, "object", None)!r}"
        )

    input_tokens = getattr(response, "input_tokens", None)
    if (
        isinstance(input_tokens, bool)
        or not isinstance(input_tokens, int)
        or input_tokens < 1
    ):
        raise RuntimeError(
            f"Invalid input_tokens in provider response: expected a positive "
            f"integer excluding booleans, got {input_tokens!r}"
        )

    return input_tokens


def make_source_token_counter(client):
    """Create a cached token counter for source text.

    Args:
        client: Client used to count input tokens through the provider API.

    Returns:
        A callable that accepts non-empty text and returns its input-token
        count, reusing cached counts for repeated text.
    """

    input_tokens_by_text = {}

    def source_token_counter(text):
        """Return the provider-reported token count for non-empty text."""
        validate_nonempty_string(text)

        if text not in input_tokens_by_text:
            input_tokens = count_request_input_tokens(client, text)
            input_tokens_by_text[text] = input_tokens
        else:
            input_tokens = input_tokens_by_text[text]

        return input_tokens

    return source_token_counter
