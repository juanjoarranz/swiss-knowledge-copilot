"""Check conservative USD reservation amounts and their use by HTTP admission."""

from decimal import Decimal
from unittest.mock import Mock, call

import pytest
from fastapi.testclient import TestClient

from backend.app import admission_budget, main


@pytest.mark.parametrize(
    ("amount_usd", "expected"),
    [
        (Decimal(0), 0),
        (Decimal("0.000005"), 5),
        (Decimal("0.0000001"), 1),
        (Decimal("0.0042110001"), 4_212),
    ],
)
def test_usd_to_micros_rounds_up_to_whole_micros(amount_usd, expected):
    converted = admission_budget.usd_to_micros(amount_usd)

    assert type(converted) is int
    assert converted == expected


@pytest.mark.parametrize(
    "amount_usd",
    [
        Decimal("-0.000001"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
        0.001,
        1,
        False,
    ],
)
def test_usd_to_micros_rejects_invalid_amounts(amount_usd):
    with pytest.raises(ValueError):
        admission_budget.usd_to_micros(amount_usd)


@pytest.mark.parametrize(
    ("max_input_tokens", "max_output_tokens", "expected"),
    [(16_000, 4_096, 4_212), (1, 1, 165)],
)
def test_reservation_includes_embedding_and_ceilings_the_total(
    max_input_tokens, max_output_tokens, expected
):
    reserved = admission_budget.reservation_cost_micros(
        max_input_tokens=max_input_tokens,
        max_output_tokens=max_output_tokens,
    )

    assert type(reserved) is int
    assert reserved == expected


@pytest.mark.parametrize(("max_input_tokens", "max_output_tokens"), [(True, 1), (1, 0)])
def test_invalid_generation_bounds_are_rejected(max_input_tokens, max_output_tokens):
    with pytest.raises(ValueError):
        admission_budget.reservation_cost_micros(
            max_input_tokens=max_input_tokens,
            max_output_tokens=max_output_tokens,
        )


@pytest.mark.parametrize("limit", [-1, False, 4_212.0])
def test_binding_rejects_invalid_monthly_limits(limit):
    store = Mock()

    with pytest.raises(ValueError):
        admission_budget.build_admit_request(
            store,
            monthly_limit_micros=limit,
            max_input_tokens=16_000,
            max_output_tokens=4_096,
        )

    store.reserve.assert_not_called()


def test_zero_monthly_limit_is_forwarded_to_the_store():
    store = Mock()
    admit_request = admission_budget.build_admit_request(
        store,
        monthly_limit_micros=0,
        max_input_tokens=16_000,
        max_output_tokens=4_096,
    )

    admit_request("request-1")

    store.reserve.assert_called_once_with(
        "request-1", reservation_micros=4_212, monthly_limit_micros=0
    )


def test_http_reserves_conservative_amount_before_entering_the_core():
    pipeline = Mock()
    pipeline.answer.return_value = {
        "status": "abstention",
        "language": "en",
        "caveats": [],
        "needs_legal_disclaimer": False,
        "abstention_reason": "The retrieved evidence is insufficient.",
    }
    admit_request = admission_budget.build_admit_request(
        pipeline.store,
        monthly_limit_micros=10_000,
        max_input_tokens=main.MAX_INPUT_TOKENS,
        max_output_tokens=main.MAX_OUTPUT_TOKENS,
    )
    app = main.create_app(
        check_readiness=lambda: None,
        admit_request=admit_request,
        answer_question=pipeline.answer,
    )
    question = "What does the charter require?"

    with TestClient(app) as client:
        response = client.post(
            "/api/answer", json={"question": question, "language": "en"}
        )

    assert response.status_code == 200
    assert pipeline.mock_calls == [
        call.store.reserve(
            response.headers["X-Request-ID"],
            reservation_micros=4_212,
            monthly_limit_micros=10_000,
        ),
        call.answer(question, "en"),
    ]
