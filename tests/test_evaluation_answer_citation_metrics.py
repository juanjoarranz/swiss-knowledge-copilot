"""Check the denominators for citation precision and completeness."""

import pytest

from knowledge_copilot.evaluation.answer_citation_metrics import (
    summarize_answer_citations,
)


def completed_record(category, *claims):
    return {
        "category": category,
        "attempt_status": "completed",
        "review": {"claims": list(claims)},
    }


ENTAILED = {"claim_index": 0, "cited": True, "usable": True, "entailed": True}
NOT_ENTAILED = {"claim_index": 0, "cited": True, "usable": True, "entailed": False}
UNUSABLE = {"claim_index": 1, "cited": True, "usable": False, "entailed": False}
UNCITED = {"claim_index": 2, "cited": False, "usable": False, "entailed": False}


def test_counts_reviewed_claims_across_delivered_answers():
    records = [
        completed_record("answerable", ENTAILED, NOT_ENTAILED, UNUSABLE),
        completed_record("unsupported", UNCITED),
        completed_record("out-of-domain"),
        {
            "category": "answerable",
            "attempt_status": "operational_failure",
            "review": {"claims": [], "delivered_claim_groups": []},
        },
    ]

    assert summarize_answer_citations(records) == {
        "citation_precision": {"numerator": 1, "denominator": 3, "rate": 1 / 3},
        "citation_completeness": {"numerator": 2, "denominator": 4, "rate": 0.5},
    }


def test_uncited_claim_has_no_precision_rate_and_zero_completeness():
    assert summarize_answer_citations([completed_record("answerable", UNCITED)]) == {
        "citation_precision": {"numerator": 0, "denominator": 0, "rate": None},
        "citation_completeness": {"numerator": 0, "denominator": 1, "rate": 0.0},
    }


@pytest.mark.parametrize("records", [[], [completed_record("out-of-domain")]])
def test_no_delivered_claims_means_both_rates_are_undefined(records):
    assert summarize_answer_citations(records) == {
        "citation_precision": {"numerator": 0, "denominator": 0, "rate": None},
        "citation_completeness": {"numerator": 0, "denominator": 0, "rate": None},
    }
