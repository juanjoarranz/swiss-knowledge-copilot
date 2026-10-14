import pytest

from knowledge_copilot.evaluation.metrics import expected_locator_ranks


def test_expected_locators_receive_their_first_rank_or_none():
    hits = [
        {"locator": "fadp#art-4"},
        {"locator": "fadp#art-19"},
        {"locator": "dpo#art-14"},
    ]

    assert expected_locator_ranks(
        hits, ["fadp#art-19", "dpo#art-14", "ai-act#art-4"],
    ) == {"fadp#art-19": 2, "dpo#art-14": 3, "ai-act#art-4": None}


@pytest.mark.parametrize("strategy", ["a:whole:v1", "b:c1500:o200:v1"])
def test_language_variants_and_child_units_do_not_change_locator_identity(strategy):
    hits = [
        {"retrieval_id": f"fadp.fr#art-19|{strategy}:0000", "locator": "fadp#art-19"},
        {"retrieval_id": f"fadp.en#art-19|{strategy}:0001", "locator": "fadp#art-19"},
        {"retrieval_id": f"dpo.fr#art-14|{strategy}:0000", "locator": "dpo#art-14"},
    ]

    assert expected_locator_ranks(hits, ["fadp#art-19", "dpo#art-14"]) == {
        "fadp#art-19": 1,
        "dpo#art-14": 3,
    }


def test_cutoff_uses_retrieval_unit_positions_without_deduplicating_locators():
    hits = [{"locator": "fadp#art-19"} for _ in range(5)]
    hits.append({"locator": "dpo#art-14"})

    assert expected_locator_ranks(hits, ["dpo#art-14"]) == {"dpo#art-14": None}
    assert expected_locator_ranks(hits, ["dpo#art-14"], k=6) == {"dpo#art-14": 6}


def test_no_expected_evidence_produces_an_empty_mapping():
    assert expected_locator_ranks([{"locator": "fadp#art-19"}], []) == {}


def test_no_hits_preserves_expected_locators_as_missing():
    assert expected_locator_ranks([], ["fadp#art-19"]) == {"fadp#art-19": None}


@pytest.mark.parametrize("invalid_k", [True, 0, -1, 1.5])
def test_invalid_cutoff_is_rejected_even_with_empty_inputs(invalid_k):
    with pytest.raises(ValueError):
        expected_locator_ranks([], [], k=invalid_k)
