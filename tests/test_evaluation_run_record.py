"""Check reproducible retrieval run records and exclusive persistence."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from knowledge_copilot.evaluation.run_record import build_run_record, write_run_record


def batch_report() -> dict:
    return {
        "results": [{"id": "q1", "metrics": {"fact_recall": 1.0}}],
        "summary": {"eligible_question_count": 1, "fact_recall": 1.0},
        "slices": {
            "overall": {"question_count": 1, "eligible_question_count": 1},
            "by_language": {"en": {"question_count": 1}},
            "by_category": {"answerable": {"question_count": 1}},
        },
    }


def build(**overrides) -> dict:
    arguments = {
        "batch_report": batch_report(),
        "split": "development",
        "strategy": "a",
        "retrieval_path": "bm25",
        "top_k": 5,
        "settings": {
            "metric_top_k": 5,
            "branch_k": 20,
            "rrf_rank_constant": 60,
        },
        "input_fingerprints": {
            "golden_set": "golden-sha",
            "retrieval_units": "units-sha",
        },
        "timings_ms": {"total": 12.5},
        "created_at_utc": "2026-11-03T10:00:00+00:00",
    }
    arguments.update(overrides)
    return build_run_record(**arguments)


def test_record_contains_version_metadata_results_and_summary():
    record = build()

    assert record["schema_version"] == "retrieval-evaluation-run.v1"
    assert record["created_at_utc"] == "2026-11-03T10:00:00+00:00"
    assert len(record["run_fingerprint"]) == 64
    assert record["run"] == {
        "split": "development",
        "strategy": "a",
        "retrieval_path": "bm25",
        "top_k": 5,
        "settings": {
            "metric_top_k": 5,
            "branch_k": 20,
            "rrf_rank_constant": 60,
        },
        "input_fingerprints": {
            "golden_set": "golden-sha",
            "retrieval_units": "units-sha",
        },
        "timings_ms": {"total": 12.5},
        "results": batch_report()["results"],
        "summary": batch_report()["summary"],
        "slices": batch_report()["slices"],
    }


def test_timestamp_does_not_change_the_experiment_fingerprint():
    first = build(created_at_utc="2026-11-03T10:00:00+00:00")
    second = build(created_at_utc="2026-11-04T10:00:00+00:00")

    assert first["created_at_utc"] != second["created_at_utc"]
    assert first["run_fingerprint"] == second["run_fingerprint"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("strategy", "b"),
        ("retrieval_path", "rrf"),
        ("top_k", 10),
        (
            "settings",
            {"metric_top_k": 5, "branch_k": 30, "rrf_rank_constant": 60},
        ),
        ("input_fingerprints", {"golden_set": "changed"}),
        ("timings_ms", {"total": 99.0}),
        (
            "batch_report",
            {"results": [], "summary": {}, "slices": {}},
        ),
    ],
)
def test_experiment_change_changes_fingerprint(field, value):
    assert build(**{field: value})["run_fingerprint"] != build()["run_fingerprint"]


def test_mapping_insertion_order_does_not_change_fingerprint():
    first = build(input_fingerprints={"golden_set": "g", "units": "u"})
    second = build(input_fingerprints={"units": "u", "golden_set": "g"})

    assert first["run_fingerprint"] == second["run_fingerprint"]


def test_build_does_not_share_mutable_state_with_inputs():
    report = batch_report()
    fingerprints = {"golden_set": "g"}
    timings = {"total": 1.0}
    expected_report = deepcopy(report)

    record = build_run_record(
        report,
        split="development",
        strategy="a",
        retrieval_path="bm25",
        top_k=5,
        settings={
            "metric_top_k": 5,
            "branch_k": 20,
            "rrf_rank_constant": 60,
        },
        input_fingerprints=fingerprints,
        timings_ms=timings,
        created_at_utc="2026-11-03T10:00:00+00:00",
    )
    report["results"].clear()
    fingerprints["golden_set"] = "changed"
    timings["total"] = 2.0

    assert record["run"]["results"] == expected_report["results"]
    assert record["run"]["slices"] == expected_report["slices"]
    assert record["run"]["input_fingerprints"] == {"golden_set": "g"}
    assert record["run"]["timings_ms"] == {"total": 1.0}


@pytest.mark.parametrize("invalid_top_k", [True, 0, -1, 1.5])
def test_invalid_top_k_is_rejected(invalid_top_k):
    with pytest.raises(ValueError):
        build(top_k=invalid_top_k)


def test_non_finite_number_is_rejected():
    with pytest.raises(ValueError):
        build(timings_ms={"total": float("nan")})


def test_write_round_trip_uses_utf8_json_and_final_newline(tmp_path: Path):
    record = build()
    path = tmp_path / "results" / "run.json"

    write_run_record(record, path)

    assert json.loads(path.read_text(encoding="utf-8")) == record
    assert path.read_bytes().endswith(b"\n")


def test_write_refuses_to_overwrite_existing_result(tmp_path: Path):
    path = tmp_path / "run.json"
    write_run_record(build(), path)
    original = path.read_bytes()

    with pytest.raises(FileExistsError):
        write_run_record(build(strategy="b"), path)

    assert path.read_bytes() == original
