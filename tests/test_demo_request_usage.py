"""Exercise per-request cost capture and reconciliation without provider traffic."""

from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest
from fastapi.testclient import TestClient
from openai import APITimeoutError

from backend.app import main
from backend.app.admission_store import AdmissionUnavailable
from knowledge_copilot.generation.prompt import answer_text_format
from knowledge_copilot.generation.provider import request_generation_once
from knowledge_copilot.generation.quote_alignment import QuoteAlignmentError
from knowledge_copilot.retrieval import api_usage
from knowledge_copilot.retrieval.embeddings import request_embedding_batch

QUESTION = "What does the charter require?"
PRIVATE_DETAIL = "private settlement diagnostic"


@pytest.fixture
def provider():
    embedding = SimpleNamespace(
        model="text-embedding-3-small",
        usage=SimpleNamespace(prompt_tokens=10, total_tokens=10),
        data=[SimpleNamespace(index=0, embedding=[1.0, 0.0])],
    )
    generated = SimpleNamespace(
        id="offline-response",
        _request_id="offline-provider-request",
        model="gpt-6-luna",
        status="completed",
        usage=SimpleNamespace(
            input_tokens=1_000,
            output_tokens=100,
            input_tokens_details=SimpleNamespace(cached_tokens=0, cache_write_tokens=0),
        ),
    )
    return SimpleNamespace(
        max_retries=0,
        embeddings=SimpleNamespace(create=Mock(return_value=embedding)),
        responses=SimpleNamespace(
            create=Mock(return_value=generated),
            input_tokens=SimpleNamespace(
                count=Mock(
                    return_value=SimpleNamespace(
                        object="response.input_tokens", input_tokens=1_000
                    )
                )
            ),
        ),
    )


@pytest.mark.parametrize(
    ("outcome", "expected_status", "expected_cost"),
    [
        ("success", 200, 151),
        ("invalid_citation", 502, 151),
        ("timeout", 504, None),
        ("before_provider", 503, 0),
        ("settlement_unavailable", 200, 151),
    ],
)
def test_http_reconciles_using_only_confirmed_request_usage(
    provider, tmp_path, caplog, outcome, expected_status, expected_cost
):
    ledger = tmp_path / "usage.jsonl"
    ledger.write_text("existing development ledger\n", encoding="utf-8")
    admit_request = Mock()
    reconcile_request = Mock()

    if outcome == "timeout":
        provider.responses.create.side_effect = APITimeoutError(
            request=httpx.Request("POST", "https://example.test/responses")
        )
    if outcome == "settlement_unavailable":
        reconcile_request.side_effect = AdmissionUnavailable(PRIVATE_DETAIL)

    def answer(question, language):
        admit_request.assert_called_once()
        if outcome == "before_provider":
            raise RuntimeError("Corpus resources unavailable")

        request_embedding_batch(provider, [question], ledger, dimensions=2)
        request_generation_once(
            provider,
            [{"role": "user", "content": question}],
            answer_text_format(),
            ledger,
        )
        if outcome == "invalid_citation":
            raise QuoteAlignmentError("Synthetic invalid citation")

        return {
            "status": "abstention",
            "language": language,
            "caveats": [],
            "needs_legal_disclaimer": False,
            "abstention_reason": "The retrieved evidence is insufficient.",
        }

    app = main.create_app(
        check_readiness=lambda: None,
        answer_question=answer,
        admit_request=admit_request,
        reconcile_request=reconcile_request,
    )

    with TestClient(app) as client:
        response = client.post(
            "/api/answer", json={"question": QUESTION, "language": "en"}
        )

    assert response.status_code == expected_status
    request_id = response.headers["X-Request-ID"]
    admit_request.assert_called_once_with(request_id)
    reconcile_request.assert_called_once_with(request_id, actual_micros=expected_cost)
    assert ledger.read_text(encoding="utf-8") == "existing development ledger\n"
    assert PRIVATE_DETAIL not in caplog.text
    if outcome == "settlement_unavailable":
        assert request_id in caplog.text


def test_an_attempt_without_a_usage_record_cannot_be_settled():
    with api_usage.capture_request_usage() as usage:
        assert usage.confirmed_cost_usd() == Decimal(0)
        api_usage.mark_usage_call_started()
        assert usage.confirmed_cost_usd() is None


def test_each_usage_scope_is_isolated_and_the_outer_scope_is_restored(tmp_path):
    ledger = tmp_path / "usage.jsonl"
    record = {
        "schema_version": "api-usage.v1",
        "call_id": "synthetic-call",
        "operation": "embedding",
        "model": "text-embedding-3-small",
        "cost_basis": "provider_tokens",
        "cost_usd": "0.001",
    }
    with api_usage.capture_request_usage() as first:
        api_usage.mark_usage_call_started()

        with api_usage.capture_request_usage() as second:
            assert second.confirmed_cost_usd() == Decimal(0)

        api_usage.append_usage_record(ledger, record)
        assert first.confirmed_cost_usd() == Decimal("0.001")
        assert second.confirmed_cost_usd() == Decimal(0)
    assert not ledger.exists()

    api_usage.append_usage_record(ledger, record)
    assert api_usage.read_budget_total_usd(ledger) == Decimal("0.001")
