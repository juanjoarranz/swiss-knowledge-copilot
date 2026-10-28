"""Freeze/ledger behavior with temporary files; no frozen Corpus required."""

import importlib.util
import json
from copy import deepcopy
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/audit_golden_set.py"


@pytest.fixture
def cli():
    spec = importlib.util.spec_from_file_location("golden_audit_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def audit():
    return {"fingerprint": "a" * 64, "input_sha256": {"dataset.yaml": "b" * 64},
        "annotations": {"development": {"required_facts": 85, "evidence_entries": 154},
            "reserved": {"required_facts": 47, "evidence_entries": 86}}}


@pytest.mark.parametrize("extended", [False, True])
def test_read_approvals_handles_seed_and_extended_ledger_columns(cli, tmp_path, extended):
    path = tmp_path / "review.md"
    columns = "| Question | Language | Category | Status | Notes |" if extended else "| Question | Status | Notes |"
    row = "| seed-001 | en | answerable | approved | Reviewed. |" if extended else "| seed-001 | approved | Reviewed. |"
    path.write_text(f"# Review\n\n## Review ledger\n\n{columns}\n| --- | --- | --- |\n{row}\n\n## seed-001\n\n- [x] Sources checked.\n", encoding="utf-8")
    assert cli.read_approvals(path, {"seed-001"}) == ["seed-001"]


@pytest.mark.parametrize("change", ["missing", "unexpected", "duplicate", "pending", "unchecked", "malformed"])
def test_incomplete_or_ambiguous_human_review_is_rejected(cli, tmp_path, change):
    row = "| seed-001 | approved | Reviewed. |"
    checklist = "- [x] Sources checked."
    if change == "missing":
        row = ""
    elif change == "unexpected":
        row = row.replace("seed-001", "seed-002")
    elif change == "duplicate":
        row += "\n" + row
    elif change == "pending":
        row = row.replace("approved", "pending")
    elif change == "unchecked":
        checklist = "- [ ] Sources checked."
    else:
        row = "| seed-001 | approved |"
    path = tmp_path / "review.md"
    path.write_text(f"## Review ledger\n\n| Question | Status | Notes |\n| --- | --- | --- |\n{row}\n\n## seed-001\n\n{checklist}\n", encoding="utf-8")
    with pytest.raises(ValueError):
        cli.read_approvals(path, {"seed-001"})


def test_freeze_round_trip_preserves_audit_and_writes_lf(cli, tmp_path, audit):
    path = tmp_path / "freeze.json"
    before = deepcopy(audit)
    cli.write_freeze(audit, path)
    assert audit == before
    assert cli.check_freeze(audit, path) is None
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == "golden-set-freeze.v1"
    assert payload["audit"] == audit
    assert payload["frozen_at_utc"].endswith("+00:00")
    assert b"\r\n" not in path.read_bytes()


def test_existing_freeze_cannot_be_overwritten(cli, tmp_path, audit):
    path = tmp_path / "freeze.json"
    cli.write_freeze(audit, path)
    before = path.read_bytes()
    with pytest.raises(FileExistsError):
        cli.write_freeze({"changed": True}, path)
    assert path.read_bytes() == before


def test_check_refuses_data_drift_even_if_fingerprint_field_was_kept(cli, tmp_path, audit):
    path = tmp_path / "freeze.json"
    cli.write_freeze(audit, path)
    changed = deepcopy(audit)
    changed["input_sha256"]["dataset.yaml"] = "c" * 64
    with pytest.raises(ValueError, match="freeze mismatch"):
        cli.check_freeze(changed, path)


@pytest.mark.parametrize("field,value", [
    ("schema_version", "unknown"), ("frozen_at_utc", "2026-10-28T12:00:00"),
    ("frozen_at_utc", "2026-10-28T12:00:00+02:00"), ("audit", {"changed": True}),
])
def test_check_refuses_invalid_or_changed_manifest(cli, tmp_path, audit, field, value):
    path = tmp_path / "freeze.json"
    cli.write_freeze(audit, path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload[field] = value
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError):
        cli.check_freeze(audit, path)


def test_canonical_fingerprint_ignores_mapping_order_but_preserves_list_order(cli):
    assert cli.canonical_sha256({"a": 1, "b": [2, 3]}) == cli.canonical_sha256({"b": [2, 3], "a": 1})
    assert cli.canonical_sha256({"a": [1, 2]}) != cli.canonical_sha256({"a": [2, 1]})


def test_default_command_audits_without_writing_a_freeze(cli, monkeypatch, tmp_path, audit, capsys):
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    monkeypatch.setattr(cli, "audit_golden_set", lambda root: audit)
    cli.main([])
    assert not (tmp_path / cli.MANIFEST_PATH).exists()
    assert "Read-only audit: no manifest written." in capsys.readouterr().out


def test_failed_audit_never_writes_a_freeze(cli, monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "ROOT", tmp_path)

    def broken(root):
        raise ValueError("Source mismatch.")

    monkeypatch.setattr(cli, "audit_golden_set", broken)
    with pytest.raises(SystemExit) as error:
        cli.main(["--freeze"])
    assert error.value.code == 1
    assert not (tmp_path / cli.MANIFEST_PATH).exists()
