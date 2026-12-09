"""Verify that FastAPI confirms admission before entering the RAG core."""

from unittest.mock import Mock, call
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from backend.app import main
from backend.app.admission import AdmissionDenied
from backend.app.admission_store import AdmissionUnavailable

QUESTION = {"question": "What does the charter require?", "language": "en"}
ABSTENTION = {
    "status": "abstention",
    "language": "en",
    "caveats": [],
    "needs_legal_disclaimer": False,
    "abstention_reason": "The retrieved evidence is insufficient.",
}
PRIVATE_DETAIL = "private admission diagnostic"


@pytest.fixture
def api():
    pipeline = Mock()
    pipeline.answer.return_value = ABSTENTION
    app = main.create_app(
        check_readiness=lambda: None,
        admit_request=pipeline.admit,
        answer_question=pipeline.answer,
    )
    with TestClient(app) as client:
        yield client, pipeline


def assert_safe_error(response, status, code):
    assert response.status_code == status
    request_id = response.headers["X-Request-ID"]
    assert UUID(request_id).version == 4
    assert response.json() == {"error": {"code": code, "request_id": request_id}}
    return request_id


def test_reserves_with_a_server_generated_id_before_entering_the_core(api):
    client, pipeline = api
    headers = {"X-Request-ID": "supplied-by-caller"}

    first = client.post("/api/answer", json=QUESTION, headers=headers)
    second = client.post("/api/answer", json=QUESTION, headers=headers)

    for response in (first, second):
        assert response.status_code == 200
        assert response.json() == ABSTENTION
        assert UUID(response.headers["X-Request-ID"]).version == 4
    first_id = first.headers["X-Request-ID"]
    second_id = second.headers["X-Request-ID"]
    assert first_id != second_id
    assert pipeline.mock_calls == [
        call.admit(first_id),
        call.answer(QUESTION["question"], QUESTION["language"]),
        call.admit(second_id),
        call.answer(QUESTION["question"], QUESTION["language"]),
    ]


@pytest.mark.parametrize("reason", ["minute_limit", "daily_limit", "monthly_allowance"])
def test_quota_denial_returns_429_without_entering_the_core(api, reason):
    client, pipeline = api
    pipeline.admit.side_effect = AdmissionDenied(reason)

    response = client.post("/api/answer", json=QUESTION)

    request_id = assert_safe_error(response, 429, "quota_exhausted")
    assert pipeline.mock_calls == [call.admit(request_id)]


def test_unconfirmed_admission_returns_safe_503(api, caplog):
    client, pipeline = api
    pipeline.admit.side_effect = AdmissionUnavailable(PRIVATE_DETAIL)

    response = client.post("/api/answer", json=QUESTION)

    request_id = assert_safe_error(response, 503, "service_unavailable")
    assert pipeline.mock_calls == [call.admit(request_id)]
    assert PRIVATE_DETAIL not in caplog.text


def test_validation_and_probes_do_not_reserve_usage(api):
    client, pipeline = api

    assert client.get("/healthz").status_code == 200
    assert client.get("/readyz").status_code == 200
    invalid = client.post("/api/answer", json={"question": " ", "language": "en"})
    oversized = client.post("/api/answer", content=b"x" * (main.MAX_BODY_BYTES + 1))

    assert_safe_error(invalid, 422, "invalid_request")
    assert_safe_error(oversized, 413, "request_too_large")
    assert pipeline.mock_calls == []


def test_missing_admission_configuration_leaves_service_unready():
    answer = Mock()
    app = main.create_app(check_readiness=lambda: None, answer_question=answer)

    with TestClient(app) as client:
        assert client.get("/healthz").status_code == 200
        assert client.get("/readyz").status_code == 503
        response = client.post("/api/answer", json=QUESTION)

    assert_safe_error(response, 503, "service_unavailable")
    answer.assert_not_called()


def test_core_failure_keeps_the_id_used_for_the_reservation(api):
    client, pipeline = api
    pipeline.answer.side_effect = RuntimeError(PRIVATE_DETAIL)

    response = client.post("/api/answer", json=QUESTION)

    request_id = assert_safe_error(response, 503, "service_unavailable")
    assert pipeline.mock_calls == [
        call.admit(request_id),
        call.answer(QUESTION["question"], QUESTION["language"]),
    ]
