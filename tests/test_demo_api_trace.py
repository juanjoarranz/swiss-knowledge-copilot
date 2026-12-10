"""Verify the private API event for admitted and rejected demo requests."""

import json
import logging
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from backend.app import main
from backend.app.admission import AdmissionDenied
from backend.app.admission_budget import build_admit_request
from backend.app.admission_store import AdmissionUnavailable
from knowledge_copilot.generation.quote_alignment import QuoteAlignmentError
from knowledge_copilot.retrieval.api_usage import (
    append_usage_record,
    mark_usage_call_started,
)

QUESTION = "synthetic-private-question"
ANSWER = "synthetic-private-answer"
SECRET = "synthetic-private-secret"
DETAIL = "synthetic-private-exception"


def api_events(caplog):
    events = []
    for record in caplog.records:
        message = record.getMessage()
        if message.startswith("{"):
            event = json.loads(message)
            if event.get("event") == "api_request_completed":
                events.append(event)
    return events


@pytest.mark.parametrize(
    ("scenario", "status", "error_code", "admission", "reconciliation", "cost"),
    [
        ("success", 200, None, "admitted", "settled", 151),
        ("invalid", 422, "invalid_request", "not_attempted", "not_attempted", None),
        ("oversized", 413, "request_too_large", "not_attempted", "not_attempted", None),
        ("quota", 429, "quota_exhausted", "denied", "not_attempted", None),
        (
            "store_down",
            503,
            "service_unavailable",
            "unavailable",
            "not_attempted",
            None,
        ),
        (
            "invalid_citation",
            502,
            "invalid_upstream_answer",
            "admitted",
            "settled",
            151,
        ),
        ("uncertain", 503, "service_unavailable", "admitted", "retained", None),
        ("reconcile_failed", 200, None, "admitted", "failed", 151),
    ],
)
def test_browser_id_matches_a_single_sanitized_api_event(
    tmp_path,
    caplog,
    monkeypatch,
    scenario,
    status,
    error_code,
    admission,
    reconciliation,
    cost,
):
    monkeypatch.setenv("DEMO_RELEASE_ID", "offline-api-release")
    caplog.set_level(logging.INFO, logger="uvicorn.error")
    store = Mock()
    if scenario == "quota":
        store.reserve.side_effect = AdmissionDenied("minute_limit")
    if scenario == "store_down":
        store.reserve.side_effect = AdmissionUnavailable(DETAIL)
    if scenario == "reconcile_failed":
        store.reconcile.side_effect = AdmissionUnavailable(DETAIL)

    def answer(_question, language):
        mark_usage_call_started()
        if scenario == "uncertain":
            raise RuntimeError(DETAIL)
        append_usage_record(
            tmp_path / "usage.jsonl",
            {
                "schema_version": "api-usage.v1",
                "call_id": "offline-call",
                "operation": "generation",
                "model": "gpt-6-luna",
                "cost_basis": "provider_tokens",
                "cost_usd": "0.0001502",
            },
        )
        if scenario == "invalid_citation":
            raise QuoteAlignmentError(DETAIL)
        return {
            "status": "abstention",
            "language": language,
            "caveats": [],
            "needs_legal_disclaimer": False,
            "abstention_reason": ANSWER,
        }

    app = main.create_app(
        check_readiness=lambda: None,
        answer_question=answer,
        admit_request=build_admit_request(
            store,
            monthly_limit_micros=10_000,
            max_input_tokens=main.MAX_INPUT_TOKENS,
            max_output_tokens=main.MAX_OUTPUT_TOKENS,
        ),
        reconcile_request=store.reconcile,
    )
    headers = {"Authorization": f"Bearer {SECRET}"}
    with TestClient(app) as client:
        if scenario == "oversized":
            response = client.post(
                "/api/answer", content=b"x" * (main.MAX_BODY_BYTES + 1), headers=headers
            )
        else:
            question = " " if scenario == "invalid" else QUESTION
            response = client.post(
                "/api/answer",
                json={"question": question, "language": "en"},
                headers=headers,
            )

    assert response.status_code == status
    (event,) = api_events(caplog)
    duration_ms = event.pop("duration_ms")
    assert isinstance(duration_ms, (int, float)) and duration_ms >= 0
    assert event == {
        "event": "api_request_completed",
        "request_id": response.headers["X-Request-ID"],
        "release_id": "offline-api-release",
        "corpus_version": "v2",
        "status_code": status,
        "answer_status": "abstention" if status == 200 else None,
        "error_code": error_code,
        "admission": admission,
        "quota_reason": "minute_limit" if scenario == "quota" else None,
        "reserved_micros": 4_212 if admission == "admitted" else None,
        "actual_micros": cost,
        "reconciliation": reconciliation,
    }
    for sentinel in (QUESTION, ANSWER, SECRET, DETAIL):
        assert sentinel not in caplog.text


def test_health_probes_do_not_emit_answer_request_events(caplog):
    caplog.set_level(logging.INFO, logger="uvicorn.error")
    app = main.create_app(check_readiness=lambda: None, admit_request=Mock())

    with TestClient(app) as client:
        assert client.get("/healthz").status_code == 200
        assert client.get("/readyz").status_code == 200

    assert api_events(caplog) == []
