"""Verify that readiness gates answer requests without calling the provider."""

import json
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest
from fastapi.testclient import TestClient

from backend.app import main

QUESTION = {"question": "What does the charter require?", "language": "en"}
PRIVATE_DETAIL = "private readiness diagnostic"


@pytest.fixture
def serving_dependencies(monkeypatch):
    def reject_network(_transport, _request):
        pytest.fail("Readiness must not make a provider HTTP request")

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", reject_network)
    monkeypatch.setattr(
        httpx.AsyncHTTPTransport, "handle_async_request", reject_network
    )

    load_resources = Mock()
    load_reranker = Mock()
    provider_client = Mock(return_value=nullcontext())
    monkeypatch.setattr(main, "load_answer_resources", load_resources, raising=False)
    monkeypatch.setattr(main, "load_rerank_operation", load_reranker)
    monkeypatch.setattr(main, "create_embedding_client", provider_client)

    answer = Mock(
        return_value={
            "status": "abstention",
            "language": "en",
            "caveats": [],
            "needs_legal_disclaimer": False,
            "abstention_reason": "The retrieved evidence is insufficient.",
        }
    )
    return SimpleNamespace(
        load_resources=load_resources,
        load_reranker=load_reranker,
        provider_client=provider_client,
        answer=answer,
        admit=Mock(),
    )


def test_startup_validates_local_dependencies_once(serving_dependencies):
    deps = serving_dependencies
    reranker_config = json.loads(
        (main.ROOT / "configs/reranker.v1.json").read_text(encoding="utf-8")
    )

    app = main.create_app(answer_question=deps.answer, admit_request=deps.admit)
    with TestClient(app) as client:
        for _ in range(2):
            health = client.get("/healthz")
            assert health.status_code == 200
            assert health.json() == {"status": "ok"}

            readiness = client.get("/readyz")
            assert readiness.status_code == 200
            assert readiness.json() == {"status": "ready"}

        deps.answer.assert_not_called()
        deps.admit.assert_not_called()
        deps.load_resources.assert_called_once_with(main.ROOT, "a", corpus_version="v2")
        deps.load_reranker.assert_called_once_with(
            reranker_config, local_files_only=True
        )
        deps.provider_client.assert_called_once()

        answer = client.post("/api/answer", json=QUESTION)
        assert answer.status_code == 200
        deps.admit.assert_called_once_with(answer.headers["X-Request-ID"])

    deps.answer.assert_called_once_with(QUESTION["question"], QUESTION["language"])


def test_readiness_uses_the_configured_corpus_root(
    serving_dependencies, monkeypatch, tmp_path
):
    deps = serving_dependencies
    corpus_root = tmp_path / "frozen-corpus"
    monkeypatch.setenv("DEMO_CORPUS_ROOT", str(corpus_root))
    app = main.create_app(answer_question=deps.answer, admit_request=deps.admit)

    with TestClient(app) as client:
        assert client.get("/readyz").status_code == 200

    deps.load_resources.assert_called_once_with(corpus_root, "a", corpus_version="v2")
    deps.load_reranker.assert_called_once()
    deps.provider_client.assert_called_once()
    deps.admit.assert_not_called()


@pytest.mark.parametrize(
    ("dependency", "failure"),
    [
        ("load_resources", FileNotFoundError),
        ("load_resources", ValueError),
        ("load_reranker", OSError),
        ("provider_client", RuntimeError),
    ],
)
def test_failed_startup_check_leaves_process_live_and_blocks_answers(
    serving_dependencies, dependency, failure, caplog
):
    deps = serving_dependencies
    getattr(deps, dependency).side_effect = failure(PRIVATE_DETAIL)

    app = main.create_app(answer_question=deps.answer, admit_request=deps.admit)
    with TestClient(app) as client:
        health = client.get("/healthz")
        assert health.status_code == 200
        assert health.json() == {"status": "ok"}

        readiness = client.get("/readyz")
        assert readiness.status_code == 503
        assert readiness.json() == {"status": "not_ready"}

        response = client.post("/api/answer", json=QUESTION)
        assert response.status_code == 503
        payload = response.json()
        assert set(payload) == {"error"}
        error = payload["error"]
        assert set(error) == {"code", "request_id"}
        assert error["code"] == "service_unavailable"
        assert isinstance(error["request_id"], str)
        assert error["request_id"].strip()

        invalid = client.post("/api/answer", json={"question": "  ", "language": "en"})
        assert invalid.status_code == 422
        assert invalid.json()["error"]["code"] == "invalid_request"

    deps.answer.assert_not_called()
    deps.admit.assert_not_called()
    if dependency != "provider_client":
        deps.provider_client.assert_not_called()
    assert PRIVATE_DETAIL not in response.text
    assert PRIVATE_DETAIL not in caplog.text
