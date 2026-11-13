"""Check the matched reserved retrieval comparison."""

import pytest

from knowledge_copilot.evaluation.reserved_comparison import (
    compare_reserved_run_set,
)

METRICS = (
    "locator_recall",
    "fact_recall",
    "fact_full_hit_rate",
    "locator_mrr",
)


def metric_values(offset: float) -> dict:
    return {
        "locator_recall": 0.80 + offset,
        "fact_recall": 0.70 + offset,
        "fact_full_hit_rate": 0.60 + offset,
        "locator_mrr": 0.75 + offset,
    }


def metric_group(question_count: int, eligible_count: int, offset: float) -> dict:
    return {
        "question_count": question_count,
        "eligible_question_count": eligible_count,
        **metric_values(offset),
    }


def run_set() -> dict:
    items = []
    for run_id, retrieval_path, offset, index in (
        ("reserved.a.reranked", "reranked", 0.0, 1),
        ("reserved.a.bm25", "bm25", -0.1, 2),
    ):
        metrics = metric_values(offset)
        record = {
            "schema_version": "retrieval-evaluation-run.v1",
            "created_at_utc": "2026-11-08T12:00:00Z",
            "run_fingerprint": f"record-fingerprint-{index}",
            "run": {
                "split": "reserved",
                "strategy": "a",
                "retrieval_path": retrieval_path,
                "top_k": 5,
                "settings": {
                    "metric_top_k": 5,
                    "branch_k": 20,
                    "rrf_rank_constant": 60,
                },
                "input_fingerprints": {
                    "plan": "plan-fingerprint",
                    "golden_set": "golden-fingerprint",
                },
                "timings_ms": {"total": float(index * 1000)},
                "results": [],
                "summary": {
                    "eligible_question_count": 11,
                    **metrics,
                },
                "slices": {
                    "overall": metric_group(20, 11, offset),
                    "by_language": {
                        "en": metric_group(13, 8, offset),
                        "fr": metric_group(7, 3, offset),
                    },
                    "by_category": {
                        "answerable": metric_group(8, 8, offset),
                        "multi-document": metric_group(3, 3, offset),
                        "ambiguous": metric_group(3, 0, offset),
                        "unsupported": metric_group(3, 0, offset),
                        "out-of-domain": metric_group(3, 0, offset),
                    },
                },
            },
        }
        items.append({"run_id": run_id, "record": record})
    return {
        "schema_version": "reserved-retrieval-run-set.v1",
        "split": "reserved",
        "plan_fingerprint": "plan-fingerprint",
        "golden_set_fingerprint": "golden-fingerprint",
        "record_count": 2,
        "run_set_fingerprint": "reserved-run-set-fingerprint",
        "records": items,
    }


def test_compares_selected_reranked_with_matched_bm25_and_preserves_denominators():
    comparison = compare_reserved_run_set(run_set())

    assert comparison["schema_version"] == "reserved-retrieval-comparison.v1"
    assert comparison["source_run_set_fingerprint"] == ("reserved-run-set-fingerprint")
    assert comparison["split"] == "reserved"
    assert comparison["metric_top_k"] == 5
    assert comparison["row_count"] == 2
    assert [row["run_id"] for row in comparison["rows"]] == [
        "reserved.a.reranked",
        "reserved.a.bm25",
    ]
    assert comparison["rows"][0]["question_count"] == 20
    assert comparison["rows"][0]["eligible_question_count"] == 11
    assert comparison["rows"][0]["by_language"]["en"]["eligible_question_count"] == 8
    assert comparison["rows"][0]["by_language"]["fr"]["eligible_question_count"] == 3
    assert len(comparison["comparisons"]) == 1
    delta = comparison["comparisons"][0]
    assert delta["control_run_id"] == "reserved.a.bm25"
    assert delta["candidate_run_id"] == "reserved.a.reranked"
    assert delta["metric_deltas"] == pytest.approx({metric: 0.1 for metric in METRICS})


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("schema_version",), "development-retrieval-run-set.v1"),
        (("split",), "development"),
        (("record_count",), 1),
        (("records",), []),
        (("records",), None),
        (("plan_fingerprint",), None),
        (("golden_set_fingerprint",), ""),
        (("run_set_fingerprint",), None),
        (("records", 1, "run_id"), "reserved.b.bm25"),
        (("records", 1, "run_id"), "reserved.a.reranked"),
        (("records", 1, "record", "schema_version"), "other.v1"),
        (("records", 1, "record", "run_fingerprint"), None),
        (("records", 1, "record", "run"), None),
        (("records", 1, "record", "run", "split"), "development"),
        (("records", 1, "record", "run", "strategy"), "b"),
        (("records", 1, "record", "run", "retrieval_path"), "vector"),
        (("records", 1, "record", "run", "input_fingerprints", "plan"), "other"),
        (("records", 1, "record", "run", "input_fingerprints", "golden_set"), "other"),
        (("records", 1, "record", "run", "settings", "branch_k"), 10),
        (("records", 1, "record", "run", "top_k"), 10),
        (("records", 0, "record", "run", "settings", "metric_top_k"), None),
        (("records", 1, "record", "run", "summary", "eligible_question_count"), 10),
        (("records", 1, "record", "run", "slices", "overall", "question_count"), 19),
        (
            (
                "records",
                1,
                "record",
                "run",
                "slices",
                "overall",
                "eligible_question_count",
            ),
            10,
        ),
        (
            (
                "records",
                1,
                "record",
                "run",
                "slices",
                "by_language",
                "fr",
                "question_count",
            ),
            6,
        ),
        (
            (
                "records",
                1,
                "record",
                "run",
                "slices",
                "by_language",
                "fr",
                "eligible_question_count",
            ),
            2,
        ),
        (
            (
                "records",
                1,
                "record",
                "run",
                "slices",
                "by_category",
                "answerable",
                "question_count",
            ),
            7,
        ),
        (
            (
                "records",
                1,
                "record",
                "run",
                "slices",
                "by_category",
                "answerable",
                "eligible_question_count",
            ),
            7,
        ),
        (("records", 1, "record", "run", "slices", "by_language"), {}),
        (("records", 1, "record", "run", "slices", "by_category"), {}),
    ],
)
def test_rejects_unmatched_reserved_records(path, value):
    source = run_set()
    target = source
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value

    with pytest.raises(ValueError):
        compare_reserved_run_set(source)


@pytest.mark.parametrize("group_name", ["summary", "overall"])
@pytest.mark.parametrize("metric", METRICS)
@pytest.mark.parametrize("missing", [False, True])
def test_rejects_missing_or_undefined_overall_metrics(group_name, metric, missing):
    source = run_set()
    run = source["records"][0]["record"]["run"]
    group = run["summary"] if group_name == "summary" else run["slices"]["overall"]
    if missing:
        del group[metric]
    else:
        group[metric] = None

    with pytest.raises(ValueError, match="metric"):
        compare_reserved_run_set(source)


def test_preserves_undefined_slice_metrics_and_copies_rows():
    source = run_set()
    for item in source["records"]:
        categories = item["record"]["run"]["slices"]["by_category"]
        for category in ("ambiguous", "unsupported", "out-of-domain"):
            categories[category].update({metric: None for metric in METRICS})

    comparison = compare_reserved_run_set(source)

    for row in comparison["rows"]:
        for category in ("ambiguous", "unsupported", "out-of-domain"):
            assert all(
                row["by_category"][category][metric] is None for metric in METRICS
            )
    row = comparison["rows"][0]
    original = source["records"][0]["record"]
    assert row["run_fingerprint"] == "record-fingerprint-1"
    assert row["metrics"] == pytest.approx(metric_values(0.0))
    assert row["timings_ms"] == {"total": 1000.0}
    row["timings_ms"]["total"] = 0.0
    row["by_language"]["en"]["locator_recall"] = 0.0
    row["by_category"]["ambiguous"]["locator_recall"] = 0.0
    assert original["run"]["timings_ms"]["total"] == 1000.0
    assert original["run"]["slices"]["by_language"]["en"]["locator_recall"] == 0.8
    assert (
        original["run"]["slices"]["by_category"]["ambiguous"]["locator_recall"] is None
    )
