"""Check the declared matched development experiment matrix."""

import pytest

from knowledge_copilot.evaluation.experiment_matrix import (
    build_development_experiment_matrix,
)

STRATEGIES = ("a", "b")
RETRIEVAL_PATHS = ("bm25", "vector", "rrf", "reranked")


def test_matrix_declares_shared_settings_once():
    matrix = build_development_experiment_matrix()

    assert matrix["split"] == "development"
    assert matrix["settings"] == {
        "metric_top_k": 5,
        "branch_k": 20,
        "rrf_rank_constant": 60,
    }


def test_matrix_contains_all_eight_experiments_in_stable_order():
    experiments = build_development_experiment_matrix()["experiments"]

    assert experiments == [
        {
            "experiment_id": f"development.{strategy}.{retrieval_path}",
            "strategy": strategy,
            "retrieval_path": retrieval_path,
        }
        for strategy in STRATEGIES
        for retrieval_path in RETRIEVAL_PATHS
    ]


def test_experiment_identifiers_and_pairs_are_unique():
    experiments = build_development_experiment_matrix()["experiments"]

    assert len({item["experiment_id"] for item in experiments}) == 8
    assert len(
        {(item["strategy"], item["retrieval_path"]) for item in experiments}
    ) == 8


def test_reserved_split_is_not_part_of_development_matrix():
    matrix = build_development_experiment_matrix()

    assert "reserved" not in matrix["split"]
    assert all("reserved" not in item.values() for item in matrix["experiments"])


def test_custom_shared_settings_do_not_change_experiment_identity():
    default = build_development_experiment_matrix()
    custom = build_development_experiment_matrix(
        metric_top_k=10, branch_k=30, rrf_rank_constant=80
    )

    assert custom["settings"] == {
        "metric_top_k": 10,
        "branch_k": 30,
        "rrf_rank_constant": 80,
    }
    assert custom["experiments"] == default["experiments"]


@pytest.mark.parametrize(
    "arguments",
    [
        {"metric_top_k": True},
        {"metric_top_k": 0},
        {"metric_top_k": 1.5},
        {"branch_k": True},
        {"branch_k": 0},
        {"branch_k": 1.5},
        {"rrf_rank_constant": True},
        {"rrf_rank_constant": 0},
        {"rrf_rank_constant": 1.5},
    ],
)
def test_shared_settings_must_be_positive_integers(arguments):
    with pytest.raises(ValueError):
        build_development_experiment_matrix(**arguments)
