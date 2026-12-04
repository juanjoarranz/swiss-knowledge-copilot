"""Exercise the full generation input limit with an offline provider client."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from knowledge_copilot.generation.prompt import answer_text_format
from knowledge_copilot.generation.provider import request_generation_once

MESSAGES = [{"role": "user", "content": "What does the charter require?"}]
INPUT_LIMIT = 16_000


@pytest.fixture
def client():
    response = SimpleNamespace(
        id="resp-synthetic",
        _request_id="req-synthetic",
        model="gpt-6-luna",
        status="completed",
        usage=SimpleNamespace(
            input_tokens=INPUT_LIMIT,
            output_tokens=10,
            input_tokens_details=SimpleNamespace(cached_tokens=0, cache_write_tokens=0),
        ),
    )
    return SimpleNamespace(
        max_retries=0,
        responses=SimpleNamespace(
            input_tokens=SimpleNamespace(
                count=Mock(
                    return_value=SimpleNamespace(
                        object="response.input_tokens", input_tokens=INPUT_LIMIT
                    )
                )
            ),
            create=Mock(return_value=response),
        ),
    )


def test_generation_is_allowed_at_the_input_limit(client, tmp_path):
    ledger = tmp_path / "usage.jsonl"
    result = request_generation_once(
        client, MESSAGES, answer_text_format(), ledger, max_input_tokens=INPUT_LIMIT
    )

    assert result is client.responses.create.return_value
    client.responses.input_tokens.count.assert_called_once()
    client.responses.create.assert_called_once()
    assert ledger.is_file()


def test_generation_is_blocked_one_token_over_the_limit(client, tmp_path):
    client.responses.input_tokens.count.return_value.input_tokens = INPUT_LIMIT + 1
    ledger = tmp_path / "usage.jsonl"
    text_format = answer_text_format()

    with pytest.raises(ValueError):
        request_generation_once(
            client, MESSAGES, text_format, ledger, max_input_tokens=INPUT_LIMIT
        )

    client.responses.input_tokens.count.assert_called_once_with(
        model="gpt-6-luna",
        input=MESSAGES,
        reasoning={"effort": "none"},
        truncation="disabled",
        text={"format": text_format},
    )
    client.responses.create.assert_not_called()
    assert not ledger.exists()


@pytest.mark.parametrize("limit", [True, 0, -1, 16_000.0])
def test_invalid_input_limits_fail_before_provider_counting(client, tmp_path, limit):
    ledger = tmp_path / "usage.jsonl"

    with pytest.raises(ValueError):
        request_generation_once(
            client, MESSAGES, answer_text_format(), ledger, max_input_tokens=limit
        )

    client.responses.input_tokens.count.assert_not_called()
    client.responses.create.assert_not_called()
    assert not ledger.exists()
