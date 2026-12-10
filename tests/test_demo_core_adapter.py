from pathlib import Path
from unittest.mock import Mock

import httpx
import pytest
from fastapi.testclient import TestClient
from openai import APIConnectionError, APITimeoutError, RateLimitError

from backend.app.main import create_app
from knowledge_copilot.generation import runtime
from knowledge_copilot.generation.provider import GenerationRequestError
from knowledge_copilot.generation.quote_alignment import QuoteAlignmentError
from knowledge_copilot.generation.response import GenerationResponseError
from knowledge_copilot.generation.validation import AnswerValidationError

ROOT = Path(__file__).resolve().parents[1]
QUESTION = "What does the oversight section say?"
QUOTE = "Un comité assure le suivi."
PRIVATE_DETAIL = "private provider detail"


@pytest.fixture
def http_api(monkeypatch):
    def reject_network(_transport, _request):
        pytest.fail("The HTTP adapter tests must not use the network")

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", reject_network)
    core = Mock()
    monkeypatch.setattr(runtime, "answer_question", core)

    app = create_app(
        check_readiness=lambda: None,
        admit_request=lambda _request_id: None,
    )
    with TestClient(app) as client:
        yield client, core


def core_result(status, language):
    citation = {
        "citation_id": "S1",
        "title": "Example oversight charter",
        "publisher": "Example public authority",
        "canonical_url": "https://example.org/charter.pdf",
        "locator": "example-charter#oversight",
        "language": "fr",
        "authority": "unofficial_translation",
        "source_version": "2025 edition",
        "source_date_kind": "published",
        "source_date_value": "2025",
        "source_date_precision": "year",
        "pdf_page_start": 3,
        "pdf_page_end": 4,
    }
    answer = {
        "status": status,
        "language": language,
        "claims": [],
        "unsupported_parts": [],
        "abstention_reason": None,
        "caveats": [],
        "needs_legal_disclaimer": False,
    }
    if status == "abstention":
        answer["abstention_reason"] = "The passages mention a separate assessment."
        answer["caveats"] = ["The assessment applies to a different activity."]
        answer["needs_legal_disclaimer"] = language == "fr"
    else:
        answer["claims"] = [
            {
                "text": (
                    "A committee monitors implementation."
                    if language == "en"
                    else "Un comité assure le suivi de la mise en œuvre."
                ),
                "evidence": [{"citation_id": "S1", "quote": QUOTE}],
            }
        ]
    if status == "partial":
        answer["unsupported_parts"] = ["Exact annual budget"]

    return {
        "question": QUESTION,
        "language": language,
        "answer": answer,
        "passages": [
            {
                **citation,
                "text": f"{QUOTE} Additional passage text.",
                "raw_file": "data/raw/private-path.pdf",
                "raw_sha256": "internal-fingerprint",
            },
            {"citation_id": "S2", "text": "An uncited passage."},
        ],
        "retrieval": {"path": "reranked"},
        "generation": {"response_id": "internal-provider-id"},
    }, {"quote": QUOTE, **citation}


@pytest.mark.parametrize(
    ("status", "language"),
    [
        ("complete", "en"),
        ("complete", "fr"),
        ("partial", "en"),
        ("abstention", "en"),
        ("abstention", "fr"),
    ],
)
def test_normal_app_maps_validated_core_output(http_api, status, language):
    client, core = http_api
    result, citation = core_result(status, language)
    core.return_value = result

    response = client.post(
        "/api/answer", json={"question": f"  {QUESTION}  ", "language": language}
    )

    core.assert_called_once()
    call = core.call_args
    assert call.args == (QUESTION,)
    assert call.kwargs["root"] == ROOT
    assert call.kwargs["language"] == language
    assert call.kwargs["strategy"] == "a"
    assert call.kwargs["corpus_version"] == "v2"
    assert call.kwargs["retrieval_path"] == "reranked"
    assert call.kwargs.get("source_language") is None
    assert call.kwargs["cache_query_embeddings"] is False
    assert call.kwargs["cache_generation_prompt"] is False
    assert call.kwargs["max_input_tokens"] == 16_000
    assert call.kwargs["max_output_tokens"] == 4096
    assert callable(call.kwargs["client_factory"])
    assert callable(call.kwargs["rerank_factory"])

    expected = {
        "status": status,
        "language": language,
        "caveats": [],
        "needs_legal_disclaimer": status == "abstention" and language == "fr",
    }
    if status == "abstention":
        expected["abstention_reason"] = {
            "en": "The retrieved evidence is insufficient.",
            "fr": "Les passages consultés ne suffisent pas à répondre à la question.",
        }[language]
    else:
        expected["claims"] = [
            {"text": result["answer"]["claims"][0]["text"], "citations": [citation]}
        ]
    if status == "partial":
        expected["unsupported_parts"] = ["Exact annual budget"]

    assert response.status_code == 200
    assert response.json() == expected


def assert_safe_error(response, expected_status, expected_code):
    assert response.status_code == expected_status
    payload = response.json()
    assert set(payload) == {"error"}
    error = payload["error"]
    assert set(error) == {"code", "request_id"}
    assert error["code"] == expected_code
    assert isinstance(error["request_id"], str)
    assert error["request_id"].strip()
    assert PRIVATE_DETAIL not in response.text
    assert QUESTION not in response.text


def test_http_uses_the_configured_corpus_root(http_api, monkeypatch, tmp_path):
    client, core = http_api
    corpus_root = tmp_path / "frozen-corpus"
    monkeypatch.setenv("DEMO_CORPUS_ROOT", str(corpus_root))
    core.return_value, _ = core_result("abstention", "en")

    response = client.post("/api/answer", json={"question": QUESTION, "language": "en"})

    assert response.status_code == 200
    assert core.call_args.kwargs["root"] == ROOT
    assert core.call_args.kwargs["corpus_root"] == corpus_root


@pytest.mark.parametrize(
    ("exception_type", "wrapped", "status", "code"),
    [
        (APITimeoutError, False, 504, "dependency_timeout"),
        (APITimeoutError, True, 504, "dependency_timeout"),
        (APIConnectionError, False, 503, "service_unavailable"),
        (APIConnectionError, True, 503, "service_unavailable"),
        (RateLimitError, False, 429, "quota_exhausted"),
        (RateLimitError, True, 429, "quota_exhausted"),
        (AnswerValidationError, False, 502, "invalid_upstream_answer"),
        (QuoteAlignmentError, False, 502, "invalid_upstream_answer"),
        (GenerationResponseError, False, 502, "invalid_upstream_answer"),
        (GenerationRequestError, False, 502, "invalid_upstream_answer"),
        (FileNotFoundError, False, 503, "service_unavailable"),
        (ValueError, False, 503, "service_unavailable"),
        (RuntimeError, False, 503, "service_unavailable"),
    ],
)
def test_core_failures_return_controlled_errors(
    http_api, exception_type, wrapped, status, code
):
    client, core = http_api
    request = httpx.Request("POST", "https://example.org/provider")
    if exception_type is APITimeoutError:
        failure = APITimeoutError(request=request)
    elif exception_type is APIConnectionError:
        failure = APIConnectionError(request=request, message=PRIVATE_DETAIL)
    elif exception_type is RateLimitError:
        failure = RateLimitError(
            PRIVATE_DETAIL, response=httpx.Response(429, request=request), body=None
        )
    else:
        failure = exception_type(PRIVATE_DETAIL)
    if wrapped:
        wrapper = GenerationRequestError(PRIVATE_DETAIL)
        wrapper.__cause__ = failure
        failure = wrapper
    core.side_effect = failure

    response = client.post("/api/answer", json={"question": QUESTION, "language": "en"})

    core.assert_called_once()
    assert_safe_error(response, status, code)


def test_unresolvable_citation_returns_a_controlled_error(http_api):
    client, core = http_api
    result, _ = core_result("complete", "en")
    result["answer"]["claims"][0]["evidence"][0]["citation_id"] = "missing"
    core.return_value = result

    response = client.post("/api/answer", json={"question": QUESTION, "language": "en"})

    assert_safe_error(response, 502, "invalid_upstream_answer")


def test_unwrapped_generation_request_error_logs_its_own_type(http_api, caplog):
    client, core = http_api
    core.side_effect = GenerationRequestError(
        "Generation request did not complete (status='incomplete')"
    )

    with caplog.at_level("WARNING", logger="uvicorn.error"):
        response = client.post(
            "/api/answer", json={"question": QUESTION, "language": "en"}
        )

    assert_safe_error(response, 502, "invalid_upstream_answer")
    assert "exc_type=GenerationRequestError" in caplog.text
    assert "exc_type=NoneType" not in caplog.text


def test_completed_answer_logs_post_reranker_passages_without_private_content(
    http_api, caplog
):
    client, core = http_api
    result, _ = core_result("complete", "en")
    result["context"] = {
        "excluded": [{"retrieval_id": "r9", "reason": "passage_limit"}]
    }
    core.return_value = result

    with caplog.at_level("INFO", logger="uvicorn.error"):
        response = client.post(
            "/api/answer", json={"question": QUESTION, "language": "en"}
        )

    assert response.status_code == 200
    assert (
        "Answer completed: status=complete language=en "
        "selected=[S1:example-charter#oversight(fr), S2] cited=[S1] excluded=1"
        in caplog.text
    )
    assert QUESTION not in caplog.text
    assert QUOTE not in caplog.text
    assert "private-path.pdf" not in caplog.text
