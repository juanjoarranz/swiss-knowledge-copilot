"""Verify stage timings and failure propagation across the demo RAG runtime."""

import json
import logging
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest
from fastapi.testclient import TestClient
from openai import APITimeoutError

from backend.app import main
from knowledge_copilot.generation import pipeline, retrieval, runtime, tracing
from knowledge_copilot.generation.quote_alignment import QuoteAlignmentError

QUESTION = "synthetic-private-rag-question"
ANSWER = "synthetic-private-rag-answer"
CHAT_ERROR = "synthetic-private-rag-exception"
VECTOR_COMPONENT = 0.24681357
STAGES = ("embedding", "retrieval", "reranking", "generation", "validation")


@pytest.fixture
def stages(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "ROOT", tmp_path)
    monkeypatch.setenv("DEMO_RELEASE_ID", "offline-rag-release")
    configs = tmp_path / "configs"
    configs.mkdir()
    (configs / "reranker.v1.json").write_text("{}", encoding="utf-8")
    resources = {
        "embedding_dimensions": 1,
        "keyword_index": object(),
        "vector_index": object(),
        "rows": [],
        "sources_by_id": {},
        "input_manifest": {"input_fingerprint": "offline-fingerprint"},
    }
    phases = {
        "embedding": Mock(return_value=[[VECTOR_COMPONENT]]),
        "retrieval": Mock(return_value={"rrf": [("r1", 0.5)], "eligible_count": 1}),
        "reranking": Mock(return_value=[]),
        "generation": Mock(
            return_value=SimpleNamespace(model="gpt-6-luna", id="offline")
        ),
        "validation": Mock(
            return_value={
                "answer": {
                    "status": "abstention",
                    "abstention_reason": ANSWER,
                    "needs_legal_disclaimer": False,
                },
                "quote_alignments": [],
            }
        ),
    }
    monkeypatch.setattr(runtime, "load_answer_resources", Mock(return_value=resources))
    monkeypatch.setattr(
        main, "create_embedding_client", lambda _path: nullcontext(Mock())
    )
    monkeypatch.setattr(
        main, "load_rerank_operation", lambda _config: phases["reranking"]
    )
    monkeypatch.setattr(runtime, "embed_texts", phases["embedding"])
    monkeypatch.setattr(retrieval, "retrieve_candidates", phases["retrieval"])
    monkeypatch.setattr(pipeline, "request_generation_once", phases["generation"])
    monkeypatch.setattr(pipeline, "prepare_generation_response", phases["validation"])
    return phases


@pytest.mark.parametrize(
    ("failure_stage", "status_code"),
    [(None, 200), ("reranking", 503), ("generation", 504), ("validation", 502)],
)
def test_stage_events_share_browser_identity_and_stop_at_failure(
    stages, caplog, failure_stage, status_code
):
    caplog.set_level(logging.INFO, logger="uvicorn.error")
    if failure_stage == "reranking":
        stages[failure_stage].side_effect = RuntimeError(CHAT_ERROR)
    elif failure_stage == "generation":
        stages[failure_stage].side_effect = APITimeoutError(
            request=httpx.Request("POST", "https://example.test/responses")
        )
    elif failure_stage == "validation":
        stages[failure_stage].side_effect = QuoteAlignmentError(CHAT_ERROR)

    app = main.create_app(check_readiness=lambda: None, admit_request=Mock())
    with TestClient(app) as client:
        response = client.post(
            "/api/answer", json={"question": QUESTION, "language": "en"}
        )

    assert response.status_code == status_code
    request_id = response.headers["X-Request-ID"]
    events = [
        json.loads(message)
        for record in caplog.records
        if (message := record.getMessage()).startswith("{")
    ]
    api_event = next(
        event for event in events if event["event"] == "api_request_completed"
    )
    stage_events = [
        event for event in events if event["event"] == "rag_stage_completed"
    ]
    reached = (
        STAGES if failure_stage is None else STAGES[: STAGES.index(failure_stage) + 1]
    )
    assert [event["stage"] for event in stage_events] == list(reached)
    assert events.index(api_event) > events.index(stage_events[-1])
    for event in (*stage_events, api_event):
        assert event["request_id"] == request_id
        assert event["release_id"] == "offline-rag-release"
        assert event["corpus_version"] == "v2"
        assert (
            isinstance(event["duration_ms"], (float, int)) and event["duration_ms"] >= 0
        )

    assert [event["outcome"] for event in stage_events] == [
        "error" if stage == failure_stage else "ok" for stage in reached
    ]
    for event in stage_events:
        assert set(event) == {
            "event",
            "request_id",
            "stage",
            "outcome",
            "duration_ms",
            "release_id",
            "corpus_version",
        }
    for sentinel in (QUESTION, ANSWER, CHAT_ERROR, str(VECTOR_COMPONENT)):
        assert sentinel not in caplog.text


def test_stage_emitter_is_restored_after_nested_scopes():
    outer = Mock()
    inner = Mock()

    with tracing.capture_rag_trace(outer):
        with tracing.capture_rag_trace(inner), tracing.trace_stage("embedding"):
            pass
        with tracing.trace_stage("retrieval"):
            pass
    with tracing.trace_stage("generation"):
        pass

    assert [call.args[:2] for call in inner.call_args_list] == [("embedding", "ok")]
    assert [call.args[:2] for call in outer.call_args_list] == [("retrieval", "ok")]
