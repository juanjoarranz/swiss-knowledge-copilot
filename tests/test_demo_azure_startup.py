"""Exercise the deployed admission wiring with an offline Azure Table client."""

import json
import logging
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest
from azure.core.exceptions import ResourceNotFoundError
from fastapi.testclient import TestClient

from backend.app import azure_admission, main

CLIENT_ID = "12345678-1234-4567-89ab-1234567890ab"
QUESTION = {"question": "What does the charter require?", "language": "en"}
PRIVATE_DETAIL = "synthetic-private-storage-detail"
PARTITION = "demo"


class Entity(dict):
    def __init__(self, properties):
        super().__init__(properties)
        self.metadata = {"etag": 'W/"fixture"'}


@pytest.fixture
def sdk(monkeypatch):
    settings = {
        "DEMO_STORAGE_ACCOUNT": "stagingcopilot",
        "DEMO_ADMISSION_TABLE": "DemoAdmission",
        "DEMO_MANAGED_IDENTITY_CLIENT_ID": CLIENT_ID,
        "DEMO_MONTHLY_PROVIDER_MICROS": "10000",
    }
    for name, value in settings.items():
        monkeypatch.setenv(name, value)

    rows = {
        "state": {
            "PartitionKey": PARTITION,
            "RowKey": "state",
            "suspended": False,
            "last_admitted_at": "",
            "minute_requests": 0,
            "day_requests": 0,
            "monthly_committed_micros": 0,
        }
    }
    credential = MagicMock()
    credential.__enter__.return_value = credential
    table = MagicMock()
    table.__enter__.return_value = table

    def get_entity(partition_key, row_key):
        assert partition_key == PARTITION
        return Entity(rows[row_key])

    def submit_transaction(operations):
        for _, fields, *_ in operations:
            assert fields["PartitionKey"] == PARTITION
            rows.setdefault(fields["RowKey"], {}).update(fields)
        return [{} for _ in operations]

    table.get_entity.side_effect = get_entity
    table.submit_transaction.side_effect = submit_transaction
    credential_factory = Mock(return_value=credential)
    table_factory = Mock(return_value=table)
    monkeypatch.setattr(
        azure_admission, "ManagedIdentityCredential", credential_factory
    )
    monkeypatch.setattr(azure_admission, "TableClient", table_factory)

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
        credential_factory=credential_factory,
        table_factory=table_factory,
        credential=credential,
        table=table,
        rows=rows,
        answer=answer,
    )


def default_app(sdk):
    return main.create_app(check_readiness=lambda: None, answer_question=sdk.answer)


def test_lifespan_wires_admission_and_reconciliation_with_managed_identity(sdk):
    app = default_app(sdk)
    sdk.table_factory.assert_not_called()

    with TestClient(app) as client:
        assert client.get("/healthz").status_code == 200
        assert client.get("/readyz").status_code == 200
        assert client.get("/readyz").status_code == 200
        assert sdk.table.get_entity.call_count == 1
        sdk.table.submit_transaction.assert_not_called()
        sdk.answer.assert_not_called()

        response = client.post("/api/answer", json=QUESTION)

    sdk.credential_factory.assert_called_once_with(client_id=CLIENT_ID)
    sdk.table_factory.assert_called_once_with(
        endpoint="https://stagingcopilot.table.core.windows.net",
        table_name="DemoAdmission",
        credential=sdk.credential,
        retry_total=0,
        connection_timeout=3.0,
        read_timeout=5.0,
    )
    sdk.table.__exit__.assert_called_once()
    sdk.credential.__exit__.assert_called_once()
    sdk.answer.assert_called_once()
    assert response.status_code == 200
    request_id = response.headers["X-Request-ID"]
    reservation = sdk.rows[f"reservation-{request_id}"]
    assert reservation["reserved_micros"] == 4_212
    assert reservation["actual_micros"] == 0
    assert sdk.rows["state"]["day_requests"] == 1
    assert sdk.rows["state"]["monthly_committed_micros"] == 0
    assert sdk.table.submit_transaction.call_count == 2


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("DEMO_STORAGE_ACCOUNT", None),
        ("DEMO_STORAGE_ACCOUNT", "invalid/account"),
        ("DEMO_ADMISSION_TABLE", "invalid-table"),
        ("DEMO_MANAGED_IDENTITY_CLIENT_ID", "invalid-id"),
        ("DEMO_MONTHLY_PROVIDER_MICROS", "-1"),
    ],
)
def test_invalid_configuration_blocks_paid_work_before_creating_clients(
    sdk, monkeypatch, name, value
):
    if value is None:
        monkeypatch.delenv(name)
    else:
        monkeypatch.setenv(name, value)

    with TestClient(default_app(sdk)) as client:
        assert client.get("/healthz").status_code == 200
        assert client.get("/readyz").status_code == 503
        response = client.post("/api/answer", json=QUESTION)

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "service_unavailable"
    sdk.credential_factory.assert_not_called()
    sdk.table_factory.assert_not_called()
    sdk.answer.assert_not_called()


def test_unreadable_shared_state_fails_readiness_and_closes_clients(sdk, caplog):
    sdk.table.get_entity.side_effect = ResourceNotFoundError(PRIVATE_DETAIL)

    with TestClient(default_app(sdk)) as client:
        assert client.get("/healthz").status_code == 200
        assert client.get("/readyz").status_code == 503
        response = client.post("/api/answer", json=QUESTION)

    assert response.status_code == 503
    sdk.table.submit_transaction.assert_not_called()
    sdk.answer.assert_not_called()
    sdk.table.__exit__.assert_called_once()
    sdk.credential.__exit__.assert_called_once()
    assert PRIVATE_DETAIL not in caplog.text
    assert PRIVATE_DETAIL not in response.text


def test_zero_provider_allowance_denies_a_valid_question_without_provider_work(
    sdk, monkeypatch
):
    monkeypatch.setenv("DEMO_MONTHLY_PROVIDER_MICROS", "0")

    with TestClient(default_app(sdk)) as client:
        assert client.get("/readyz").status_code == 200
        response = client.post("/api/answer", json=QUESTION)

    assert response.status_code == 429
    assert response.json()["error"]["code"] == "quota_exhausted"
    sdk.table.submit_transaction.assert_not_called()
    sdk.answer.assert_not_called()


def test_offline_injection_retains_precedence_over_azure_configuration(sdk):
    admit = Mock(return_value=4_212)
    reconcile = Mock()
    app = main.create_app(
        check_readiness=lambda: None,
        answer_question=sdk.answer,
        admit_request=admit,
        reconcile_request=reconcile,
    )

    with TestClient(app) as client:
        response = client.post("/api/answer", json=QUESTION)

    assert response.status_code == 200
    sdk.table_factory.assert_not_called()
    sdk.credential_factory.assert_not_called()
    request_id = response.headers["X-Request-ID"]
    admit.assert_called_once_with(request_id)
    reconcile.assert_called_once_with(request_id, actual_micros=0)


def test_suspension_missing_at_startup_fails_closed(sdk):
    del sdk.rows["state"]["suspended"]
    with TestClient(default_app(sdk)) as client:
        assert client.get("/healthz").status_code == 200
        assert client.get("/readyz").status_code == 503
        assert client.post("/api/answer", json=QUESTION).status_code == 503
    sdk.table.submit_transaction.assert_not_called()
    sdk.answer.assert_not_called()


def test_suspension_blocks_only_new_work_and_is_visible_in_traces(sdk, caplog):
    caplog.set_level(logging.INFO, logger="uvicorn.error")
    with TestClient(default_app(sdk)) as client:
        sdk.rows["state"]["suspended"] = True
        assert client.get("/healthz").status_code == 200
        assert client.get("/readyz").status_code == 200
        response = client.post("/api/answer", json=QUESTION)
        assert response.status_code == 503
        rid = response.headers["X-Request-ID"]
        assert rid
        assert response.json() == {
            "error": {"code": "service_unavailable", "request_id": rid}
        }
        sdk.table.submit_transaction.assert_not_called()
        sdk.answer.assert_not_called()
        events = [
            json.loads(record.getMessage())
            for record in caplog.records
            if record.getMessage().startswith("{") and rid in record.getMessage()
        ]
        (event,) = events
        assert event["event"] == "api_request_completed"
        assert event["request_id"] == rid
        assert event["admission"] == "suspended"
        assert event["quota_reason"] is None
        assert event["reserved_micros"] is None
        assert event["reconciliation"] == "not_attempted"
        sdk.rows["state"]["suspended"] = False
        assert client.post("/api/answer", json=QUESTION).status_code == 200
        sdk.answer.assert_called_once()
        assert sdk.rows["state"]["day_requests"] == 1
