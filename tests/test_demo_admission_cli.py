"""Operator commands against an in-memory Azure Table boundary."""

import json
from unittest.mock import MagicMock

import pytest
from azure.core import MatchConditions
from azure.core.exceptions import ResourceModifiedError
from azure.data.tables import TableEntity, UpdateMode

from scripts import demo_admission


@pytest.fixture
def table(monkeypatch):
    client = MagicMock()
    row = TableEntity(
        PartitionKey="demo",
        RowKey="state",
        suspended=False,
        minute_requests=1,
        day_requests=9,
        monthly_committed_micros=11744,
        last_admitted_at="2026-12-14T07:57:10+00:00",
    )
    row.metadata["etag"] = "v1"
    client.get_entity.return_value = row
    factory = MagicMock()
    factory.return_value.__enter__.return_value = client
    monkeypatch.setattr(demo_admission, "TableClient", factory)
    monkeypatch.setattr(demo_admission, "AzureCliCredential", MagicMock())
    return client


def command(action, *args):
    return demo_admission.main(
        [action, "--account", "teststore", "--table", "DemoAdmission", *args]
    )


def test_status_reports_target_and_balance_without_writing(table, capsys):
    assert command("status") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["target"] == "teststore/DemoAdmission/demo/state"
    assert result["suspended"] is False
    assert result["monthly_committed_micros"] == 11744
    assert result["next_action"] == "suspend"
    assert result["confirmation"]
    table.update_entity.assert_not_called()


def test_pause_and_resume_preserve_accounting_and_use_current_version(table, capsys):
    row = table.get_entity.return_value
    original = dict(row)

    def merge(*, entity, mode, etag, match_condition):
        assert mode == UpdateMode.MERGE
        assert match_condition == MatchConditions.IfNotModified
        assert etag == row.metadata["etag"]
        assert set(entity) == {"PartitionKey", "RowKey", "suspended"}
        row.update(entity)
        row.metadata["etag"] += "x"

    table.update_entity.side_effect = merge
    for action, paused in (("suspend", True), ("resume", False)):
        assert command("status") == 0
        token = json.loads(capsys.readouterr().out)["confirmation"]
        assert command(action, "--confirm", token) == 0
        assert json.loads(capsys.readouterr().out)["suspended"] is paused
        assert row == {**original, "suspended": paused}


def test_concurrent_update_requires_new_status_without_automatic_retry(table, capsys):
    assert command("status") == 0
    token = json.loads(capsys.readouterr().out)["confirmation"]
    table.update_entity.side_effect = ResourceModifiedError("private diagnostics")
    assert command("suspend", "--confirm", token) == 1
    captured = capsys.readouterr()
    assert "status" in captured.err
    assert "private diagnostics" not in captured.err
    assert not captured.out
    assert table.update_entity.call_count == 1


@pytest.mark.parametrize("change", ["account", "table", "version", "action"])
def test_confirmation_cannot_authorize_another_target_version_or_action(
    table, capsys, change
):
    assert command("status") == 0
    token = json.loads(capsys.readouterr().out)["confirmation"]
    args = ["suspend", "--account", "teststore", "--table", "DemoAdmission"]
    if change == "account":
        args[2] = "otherstore"
    elif change == "table":
        args[4] = "OtherTable"
    elif change == "version":
        table.get_entity.return_value.metadata["etag"] = "v2"
    else:
        args[0] = "resume"
    assert demo_admission.main([*args, "--confirm", token]) == 1
    table.update_entity.assert_not_called()


def test_unconfirmed_readback_never_reports_success(table, capsys):
    assert command("status") == 0
    token = json.loads(capsys.readouterr().out)["confirmation"]
    # The simulated service acknowledges the write but still returns suspended=False.
    assert command("suspend", "--confirm", token) == 1
    captured = capsys.readouterr()
    assert not captured.out
    assert "unconfirmed" in captured.err
    assert table.update_entity.call_count == 1


@pytest.mark.parametrize("action", ["suspend", "resume"])
def test_writes_require_explicit_confirmation_before_connecting(table, action):
    with pytest.raises(SystemExit) as error:
        command(action)
    assert error.value.code == 2
    table.get_entity.assert_not_called()
    table.update_entity.assert_not_called()


def test_malformed_state_does_not_issue_confirmation(table, capsys):
    table.get_entity.return_value.metadata["etag"] = "*"
    assert command("status") == 1
    assert not capsys.readouterr().out
    table.update_entity.assert_not_called()
