"""Check the final HTTP boundary for unexpected exceptions and private details."""

import json
import logging
from unittest.mock import Mock

from fastapi.testclient import TestClient

from backend.app import main

PRIVATE_DETAIL = "synthetic-private-exception-4-4"


def test_unexpected_failure_returns_sanitized_correlated_error(caplog):
    caplog.set_level(logging.INFO, logger="uvicorn.error")
    answer = Mock(side_effect=LookupError(PRIVATE_DETAIL))
    app = main.create_app(
        check_readiness=lambda: None,
        admit_request=lambda _request_id: 4_212,
        answer_question=answer,
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/answer",
            json={"question": "What does the charter require?", "language": "en"},
        )

    request_id = response.headers["X-Request-ID"]
    assert response.status_code == 503
    assert response.json() == {
        "error": {"code": "service_unavailable", "request_id": request_id}
    }
    events = [
        json.loads(message)
        for record in caplog.records
        if (message := record.getMessage()).startswith("{")
    ]
    (event,) = [entry for entry in events if entry["event"] == "api_request_completed"]
    assert event["request_id"] == request_id
    assert event["status_code"] == 503
    assert event["error_code"] == "service_unavailable"
    assert event["answer_status"] is None
    assert event["reserved_micros"] == 4_212
    assert PRIVATE_DETAIL not in response.text
    assert PRIVATE_DETAIL not in caplog.text
    assert all(record.exc_info is None for record in caplog.records)
