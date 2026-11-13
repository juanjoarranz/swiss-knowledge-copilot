"""Check declaration of a retrieval configuration selected on development."""

from copy import deepcopy

import pytest

from knowledge_copilot.evaluation.development_selection import (
    declare_development_selection,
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


def row(experiment_id: str, strategy: str, retrieval_path: str, score: float) -> dict:
    return {
        "experiment_id": experiment_id,
        "strategy": strategy,
        "retrieval_path": retrieval_path,
        "run_fingerprint": f"fingerprint-{experiment_id}",
        "question_count": 30,
        "eligible_question_count": 21,
        "metrics": {metric_name: score for metric_name in METRIC_NAMES},
        "timings_ms": {"total": score * 100},
        "by_language": {"en": {"question_count": 22}},
        "by_category": {"answerable": {"question_count": 14}},
    }


def controlled_comparisons() -> list[dict]:
    comparisons = []
    for strategy in ("a", "b"):
        for retrieval_path in ("vector", "rrf", "reranked"):
            comparisons.append(
                {
                    "comparison_kind": "retrieval_path_vs_matched_bm25",
                    "control_experiment_id": f"development.{strategy}.bm25",
                    "candidate_experiment_id": (
                        f"development.{strategy}.{retrieval_path}"
                    ),
                    "metric_deltas": {
                        metric_name: 0.1 for metric_name in METRIC_NAMES
                    },
                }
            )
    for retrieval_path in ("bm25", "vector", "rrf", "reranked"):
        comparisons.append(
            {
                "comparison_kind": "fragmentation_b_vs_a",
                "control_experiment_id": f"development.a.{retrieval_path}",
                "candidate_experiment_id": f"development.b.{retrieval_path}",
                "metric_deltas": {
                    metric_name: 0.02 for metric_name in METRIC_NAMES
                },
            }
        )
    return comparisons


def comparison() -> dict:
    return {
        "schema_version": "development-retrieval-comparison.v1",
        "source_run_set_fingerprint": "development-run-set-fingerprint",
        "split": "development",
        "settings": {
            "metric_top_k": 5,
            "branch_k": 20,
            "rrf_rank_constant": 60,
        },
        "metric_top_k": 5,
        "row_count": 8,
        "rows": [
            row(experiment_id, strategy, retrieval_path, 0.70 + index / 100)
            for index, (experiment_id, strategy, retrieval_path) in enumerate(
                EXPERIMENTS
            )
        ],
        "controlled_comparisons": controlled_comparisons(),
    }


def declare(**overrides) -> dict:
    arguments = {
        "comparison": comparison(),
        "selected_experiment_id": "development.b.rrf",
        "rationale": "Best fact completeness with acceptable measured latency.",
        "decided_at_utc": "2026-11-06T10:00:00+00:00",
    }
    arguments.update(overrides)
    return declare_development_selection(**arguments)


def test_declares_complete_configuration_evidence_and_supporting_comparisons():
    selection = declare()

    assert selection["schema_version"] == "development-retrieval-selection.v1"
    assert selection["decided_at_utc"] == "2026-11-06T10:00:00+00:00"
    assert len(selection["selection_fingerprint"]) == 64
    assert selection["source_run_set_fingerprint"] == (
        "development-run-set-fingerprint"
    )
    assert selection["selection_scope"] == "development-only"
    assert selection["reserved_status"] == "locked-unseen"
    assert selection["selected_experiment_id"] == "development.b.rrf"
    assert selection["selected_configuration"] == {
        "strategy": "b",
        "retrieval_path": "rrf",
        "metric_top_k": 5,
        "branch_k": 20,
        "rrf_rank_constant": 60,
    }
    assert selection["selection_policy"] == {
        "decision_type": "human-declared",
        "automatic_ranking": False,
        "composite_score": None,
    }
    assert selection["rationale"] == (
        "Best fact completeness with acceptable measured latency."
    )
    assert selection["selected_evidence"] == comparison()["rows"][6]
    assert [
        item["comparison_kind"] for item in selection["supporting_comparisons"]
    ] == ["retrieval_path_vs_matched_bm25", "fragmentation_b_vs_a"]
    assert all(
        item["candidate_experiment_id"] == "development.b.rrf"
        for item in selection["supporting_comparisons"]
    )


def test_timestamp_does_not_change_the_selection_fingerprint():
    first = declare(decided_at_utc="2026-11-06T10:00:00+00:00")
    second = declare(decided_at_utc="2026-11-06T11:00:00+00:00")

    assert first["decided_at_utc"] != second["decided_at_utc"]
    assert first["selection_fingerprint"] == second["selection_fingerprint"]


@pytest.mark.parametrize(
    "override",
    [
        {"selected_experiment_id": "development.a.vector"},
        {"rationale": "Lower latency was preferred after reviewing equal metrics."},
    ],
)
def test_decision_change_changes_the_selection_fingerprint(override):
    assert declare(**override)["selection_fingerprint"] != declare()[
        "selection_fingerprint"
    ]


def test_selecting_the_matched_bm25_control_needs_no_candidate_delta():
    selection = declare(selected_experiment_id="development.a.bm25")

    assert selection["selected_configuration"]["retrieval_path"] == "bm25"
    assert selection["supporting_comparisons"] == []


@pytest.mark.parametrize(
    "mutate",
    [
        lambda value: value.__setitem__("schema_version", "wrong"),
        lambda value: value.__setitem__("split", "reserved"),
        lambda value: value.__setitem__("row_count", 7),
        lambda value: value["rows"].pop(),
        lambda value: value["rows"].reverse(),
    ],
)
def test_rejects_a_wrong_incomplete_or_misordered_comparison(mutate):
    value = comparison()
    mutate(value)

    with pytest.raises(ValueError):
        declare(comparison=value)


@pytest.mark.parametrize(
    ("selected_experiment_id", "rationale"),
    [
        ("development.c.rrf", "Reason"),
        ("reserved.b.rrf", "Reason"),
        ("development.b.rrf", ""),
        ("development.b.rrf", "   "),
        ("development.b.rrf", None),
    ],
)
def test_rejects_an_unknown_selection_or_missing_rationale(
    selected_experiment_id, rationale
):
    with pytest.raises(ValueError):
        declare(
            selected_experiment_id=selected_experiment_id,
            rationale=rationale,
        )


@pytest.mark.parametrize("metric_name", METRIC_NAMES)
def test_rejects_undefined_selected_evidence(metric_name):
    value = comparison()
    value["rows"][6]["metrics"][metric_name] = None

    with pytest.raises(ValueError):
        declare(comparison=value)


def test_input_and_selection_do_not_share_mutable_state():
    value = comparison()
    before = deepcopy(value)

    selection = declare(comparison=value)
    selection["selected_configuration"]["branch_k"] = 999
    selection["selected_evidence"]["metrics"]["fact_recall"] = 0.0
    selection["supporting_comparisons"][0]["metric_deltas"]["fact_recall"] = 0.0

    assert value == before
