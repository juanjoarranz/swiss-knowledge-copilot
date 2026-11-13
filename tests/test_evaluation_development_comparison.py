"""Check comparison of matched development retrieval run records."""

from copy import deepcopy

import pytest

from knowledge_copilot.evaluation.development_comparison import (
    compare_development_run_set,
)

EXPERIMENTS = [
    ("development.a.bm25", "a", "bm25"),
    ("development.a.vector", "a", "vector"),
    ("development.a.rrf", "a", "rrf"),
    ("development.a.reranked", "a", "reranked"),
    ("development.b.bm25", "b", "bm25"),
    ("development.b.vector", "b", "vector"),
    ("development.b.rrf", "b", "rrf"),
    ("development.b.reranked", "b", "reranked"),
]
METRIC_NAMES = (
    "locator_recall",
    "fact_recall",
    "fact_full_hit_rate",
    "locator_mrr",
)
SCORES = {
    "development.a.bm25": (0.70, 0.60, 0.50, 0.65),
    "development.a.vector": (0.75, 0.65, 0.55, 0.70),
    "development.a.rrf": (0.80, 0.70, 0.60, 0.75),
    "development.a.reranked": (0.82, 0.72, 0.62, 0.77),
    "development.b.bm25": (0.72, 0.62, 0.52, 0.67),
    "development.b.vector": (0.78, 0.68, 0.58, 0.73),
    "development.b.rrf": (0.83, 0.73, 0.63, 0.78),
    "development.b.reranked": (0.85, 0.75, 0.65, 0.80),
}


def metric_mapping(experiment_id: str) -> dict:
    return dict(zip(METRIC_NAMES, SCORES[experiment_id]))


def slices(metrics: dict) -> dict:
    overall = {
        "question_count": 30,
        "eligible_question_count": 21,
        "full_hit_count": 12,
        **metrics,
    }
    return {
        "overall": overall,
        "by_language": {
            "en": {
                "question_count": 22,
                "eligible_question_count": 16,
                "full_hit_count": 9,
                **metrics,
            },
            "fr": {
                "question_count": 8,
                "eligible_question_count": 5,
                "full_hit_count": 3,
                **metrics,
            },
        },
        "by_category": {
            "answerable": {
                "question_count": 14,
                "eligible_question_count": 14,
                "full_hit_count": 9,
                **metrics,
            },
            "multi-document": {
                "question_count": 7,
                "eligible_question_count": 7,
                "full_hit_count": 3,
                **metrics,
            },
            "unsupported": {
                "question_count": 4,
                "eligible_question_count": 0,
                "full_hit_count": 0,
                "locator_recall": None,
                "fact_recall": None,
                "fact_full_hit_rate": None,
                "locator_mrr": None,
            },
        },
    }


def run_set() -> dict:
    records = []
    for index, (experiment_id, strategy, retrieval_path) in enumerate(
        EXPERIMENTS, start=1
    ):
        metrics = metric_mapping(experiment_id)
        records.append(
            {
                "experiment_id": experiment_id,
                "record": {
                    "schema_version": "retrieval-evaluation-run.v1",
                    "created_at_utc": "2026-11-05T10:00:00+00:00",
                    "run_fingerprint": f"run-fingerprint-{index}",
                    "run": {
                        "split": "development",
                        "strategy": strategy,
                        "retrieval_path": retrieval_path,
                        "top_k": 5,
                        "settings": {
                            "metric_top_k": 5,
                            "branch_k": 20,
                            "rrf_rank_constant": 60,
                        },
                        "input_fingerprints": {
                            "golden_set": "frozen-golden-fingerprint"
                        },
                        "timings_ms": {"total": float(index * 10)},
                        "results": [],
                        "summary": {
                            "eligible_question_count": 21,
                            "full_hit_count": 12,
                            **metrics,
                        },
                        "slices": slices(metrics),
                    },
                },
            }
        )
    return {
        "schema_version": "development-retrieval-run-set.v1",
        "split": "development",
        "golden_set_fingerprint": "frozen-golden-fingerprint",
        "settings": {
            "metric_top_k": 5,
            "branch_k": 20,
            "rrf_rank_constant": 60,
        },
        "record_count": 8,
        "run_set_fingerprint": "development-run-set-fingerprint",
        "records": records,
    }


def test_builds_eight_ordered_rows_with_metrics_denominators_slices_and_timings():
    comparison = compare_development_run_set(run_set())

    assert comparison["schema_version"] == "development-retrieval-comparison.v1"
    assert comparison["source_run_set_fingerprint"] == (
        "development-run-set-fingerprint"
    )
    assert comparison["split"] == "development"
    assert comparison["metric_top_k"] == 5
    assert comparison["settings"] == {
        "metric_top_k": 5,
        "branch_k": 20,
        "rrf_rank_constant": 60,
    }
    assert comparison["row_count"] == 8
    assert [row["experiment_id"] for row in comparison["rows"]] == [
        experiment_id for experiment_id, _, _ in EXPERIMENTS
    ]

    first = comparison["rows"][0]
    assert first == {
        "experiment_id": "development.a.bm25",
        "strategy": "a",
        "retrieval_path": "bm25",
        "run_fingerprint": "run-fingerprint-1",
        "question_count": 30,
        "eligible_question_count": 21,
        "metrics": {
            "locator_recall": 0.70,
            "fact_recall": 0.60,
            "fact_full_hit_rate": 0.50,
            "locator_mrr": 0.65,
        },
        "timings_ms": {"total": 10.0},
        "by_language": slices(metric_mapping("development.a.bm25"))["by_language"],
        "by_category": slices(metric_mapping("development.a.bm25"))["by_category"],
    }


def test_builds_six_path_deltas_against_strategy_matched_bm25():
    comparisons = compare_development_run_set(run_set())["controlled_comparisons"]
    path_deltas = [
        item
        for item in comparisons
        if item["comparison_kind"] == "retrieval_path_vs_matched_bm25"
    ]

    assert len(path_deltas) == 6
    first = path_deltas[0]
    assert first["control_experiment_id"] == "development.a.bm25"
    assert first["candidate_experiment_id"] == "development.a.vector"
    assert first["metric_deltas"] == pytest.approx(
        {
            "locator_recall": 0.05,
            "fact_recall": 0.05,
            "fact_full_hit_rate": 0.05,
            "locator_mrr": 0.05,
        }
    )


def test_builds_four_fragmentation_deltas_with_the_retrieval_path_fixed():
    comparisons = compare_development_run_set(run_set())["controlled_comparisons"]
    fragmentation_deltas = [
        item
        for item in comparisons
        if item["comparison_kind"] == "fragmentation_b_vs_a"
    ]

    assert len(fragmentation_deltas) == 4
    vector = next(
        item
        for item in fragmentation_deltas
        if item["candidate_experiment_id"] == "development.b.vector"
    )
    assert vector["control_experiment_id"] == "development.a.vector"
    assert vector["metric_deltas"] == pytest.approx(
        {
            "locator_recall": 0.03,
            "fact_recall": 0.03,
            "fact_full_hit_rate": 0.03,
            "locator_mrr": 0.03,
        }
    )


def test_comparison_does_not_rank_or_select_a_winner():
    comparison = compare_development_run_set(run_set())

    assert "ranking" not in comparison
    assert "selected_experiment_id" not in comparison
    assert comparison["rows"][0]["experiment_id"] == "development.a.bm25"
    assert comparison["rows"][-1]["experiment_id"] == "development.b.reranked"


@pytest.mark.parametrize(
    "mutate",
    [
        lambda value: value.__setitem__("schema_version", "wrong"),
        lambda value: value.__setitem__("split", "reserved"),
        lambda value: value.__setitem__("record_count", 7),
        lambda value: value["records"].pop(),
        lambda value: value["records"].reverse(),
    ],
)
def test_rejects_a_wrong_incomplete_or_misordered_run_set(mutate):
    value = run_set()
    mutate(value)

    with pytest.raises(ValueError):
        compare_development_run_set(value)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda value: value["records"][0]["record"]["run"].__setitem__(
            "split", "reserved"
        ),
        lambda value: value["records"][0]["record"]["run"]["settings"].__setitem__(
            "branch_k", 30
        ),
        lambda value: value["records"][0]["record"]["run"][
            "input_fingerprints"
        ].__setitem__("golden_set", "different"),
        lambda value: value["records"][0]["record"]["run"].__setitem__(
            "top_k", 10
        ),
    ],
)
def test_rejects_a_record_that_is_not_matched_to_the_run_set(mutate):
    value = run_set()
    mutate(value)

    with pytest.raises(ValueError):
        compare_development_run_set(value)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda value: value["records"][0]["record"]["run"]["summary"].__setitem__(
            "eligible_question_count", 20
        ),
        lambda value: value["records"][0]["record"]["run"]["slices"]["overall"].__setitem__(
            "question_count", 29
        ),
        lambda value: value["records"][0]["record"]["run"]["slices"][
            "by_language"
        ]["fr"].__setitem__("eligible_question_count", 4),
    ],
)
def test_rejects_incomparable_denominators(mutate):
    value = run_set()
    mutate(value)

    with pytest.raises(ValueError):
        compare_development_run_set(value)


@pytest.mark.parametrize("metric_name", METRIC_NAMES)
def test_rejects_an_undefined_overall_metric(metric_name):
    value = run_set()
    value["records"][0]["record"]["run"]["summary"][metric_name] = None

    with pytest.raises(ValueError):
        compare_development_run_set(value)


def test_input_and_comparison_do_not_share_mutable_state():
    value = run_set()
    before = deepcopy(value)

    comparison = compare_development_run_set(value)
    comparison["settings"]["branch_k"] = 999
    comparison["rows"][0]["timings_ms"]["total"] = 999.0
    comparison["rows"][0]["by_language"]["en"]["question_count"] = 0

    assert value == before
