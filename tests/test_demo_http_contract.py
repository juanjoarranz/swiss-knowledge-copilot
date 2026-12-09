from collections.abc import Iterator
from typing import Literal

import pytest
from fastapi.testclient import TestClient

from backend.app.main import create_app
from backend.app.schemas import AbstentionResponse

Language = Literal["en", "fr"]
BODY_LIMIT = 16_384


@pytest.fixture
def api() -> Iterator[tuple[TestClient, list[tuple[str, Language]]]]:
    calls: list[tuple[str, Language]] = []

    def answer_question(question: str, language: Language) -> AbstentionResponse:
        calls.append((question, language))
        return AbstentionResponse(
            status="abstention",
            language=language,
            caveats=[],
            needs_legal_disclaimer=False,
            abstention_reason="The retrieved evidence is insufficient.",
        )

    app = create_app(
        answer_question=answer_question,
        check_readiness=lambda: None,
        admit_request=lambda _request_id: None,
    )
    with TestClient(app) as client:
        yield client, calls


@pytest.mark.parametrize(
    ("question", "language"),
    [("What does the charter require?", "en"), ("é" * 1_000, "fr")],
)
def test_valid_question_reaches_service_once(api, question, language):
    client, calls = api

    response = client.post(
        "/api/answer", json={"question": f"  {question}  ", "language": language}
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "abstention",
        "language": language,
        "caveats": [],
        "needs_legal_disclaimer": False,
        "abstention_reason": "The retrieved evidence is insufficient.",
    }
    assert calls == [(question, language)]


@pytest.mark.parametrize(
    "payload",
    [
        {"question": "", "language": "en"},
        {"question": " \t ", "language": "fr"},
        {"question": "What does the charter require?"},
        {"question": "What does the charter require?", "language": "de"},
        {"question": "private sentinel", "language": "en", "strategy": "B"},
        {"question": "x" * 1_001, "language": "en"},
        {"question": 12, "language": "en"},
    ],
)
def test_invalid_payload_is_rejected_before_service_call(api, payload):
    client, calls = api

    response = client.post("/api/answer", json=payload)

    assert response.status_code == 422
    assert_safe_error(response.json(), "invalid_request")
    assert calls == []


def test_malformed_json_is_rejected_before_service_call(api):
    client, calls = api

    response = client.post(
        "/api/answer",
        content=b'{"question":"private sentinel"',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert_safe_error(response.json(), "invalid_request")
    assert calls == []


@pytest.mark.parametrize("streamed", [False, True])
def test_body_limit_is_checked_before_json_validation(api, streamed):
    client, calls = api
    body = b"x" * (BODY_LIMIT + 1)
    content = iter((body[:BODY_LIMIT], body[BODY_LIMIT:])) if streamed else body

    response = client.post(
        "/api/answer", content=content, headers={"Content-Type": "application/json"}
    )

    if streamed:
        assert "content-length" not in response.request.headers
    assert response.status_code == 413
    assert_safe_error(response.json(), "request_too_large")
    assert calls == []


def assert_safe_error(payload, code):
    assert set(payload) == {"error"}
    error = payload["error"]
    assert set(error) == {"code", "request_id"}
    assert error["code"] == code
    assert isinstance(error["request_id"], str)
    assert error["request_id"].strip()
