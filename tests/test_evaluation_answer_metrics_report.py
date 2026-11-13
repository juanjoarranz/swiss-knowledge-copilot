"""Check that report groups use matching reviewed records and original attempts."""

from copy import deepcopy

import pytest

from knowledge_copilot.evaluation.answer_metrics_report import (
    build_answer_metrics_report,
)

PLAN = "evaluation-plan"


def reviewed_record(question_id, split, language, category, expected, failed=False):
    return {
        "question_id": question_id,
        "split": split,
        "language": language,
        "category": category,
        "expected_behavior": expected,
        "attempt_status": "operational_failure" if failed else "completed",
        "review": {
            "fact_verdicts": (
                {}
                if category == "out-of-domain"
                else {"f1": "missing" if failed else "complete"}
            ),
            "claims": (
                [
                    {
                        "cited": True,
                        "usable": True,
                        "entailed": True,
                        "materially_incorrect": False,
                    }
                ]
                if category == "answerable" and not failed
                else []
            ),
            "observed_behavior": (
                "operational_failure"
                if failed
                else "abstention" if expected == "abstain" else "complete_answer"
            ),
            "behavior_agrees": not failed,
        },
    }


def original_attempt(record, elapsed_ms, cost):
    return {
        **{
            key: record[key]
            for key in (
                "question_id",
                "split",
                "language",
                "category",
                "expected_behavior",
            )
        },
        "plan_fingerprint": PLAN,
        "status": record["attempt_status"],
        "elapsed_ms": elapsed_ms,
        "usage": {"records": [{"cost_basis": "provider_tokens", "cost_usd": cost}]},
    }


@pytest.fixture
def report_inputs():
    dev = reviewed_record(
        "dev-001", "development", "en", "answerable", "answer_with_citations"
    )
    abstention = reviewed_record(
        "reserved-001", "reserved", "en", "out-of-domain", "abstain"
    )
    failure = reviewed_record(
        "reserved-002",
        "reserved",
        "fr",
        "answerable",
        "answer_with_citations",
        failed=True,
    )
    ledger = {
        "schema_version": "answer-review-ledger.v1",
        "review_state": "approved",
        "plan_fingerprint": PLAN,
        "records": [dev, abstention, failure],
    }
    attempts = [
        original_attempt(failure, 900, "0.03"),
        original_attempt(dev, 100, "0.01"),
        original_attempt(abstention, 200, "0.02"),
    ]
    return ledger, attempts


def test_reports_splits_languages_and_categories_without_mixing_attempts(report_inputs):
    ledger, attempts = report_inputs
    before = deepcopy(report_inputs)

    report = build_answer_metrics_report(ledger, attempts)

    assert report["schema_version"] == "answer-metrics-report.v1"
    assert report["plan_fingerprint"] == PLAN
    assert set(report["by_split"]) == {"development", "reserved"}
    development = report["by_split"]["development"]
    reserved = report["by_split"]["reserved"]
    assert development["overall"]["facts"]["fully_correct_answer_rate"]["rate"] == 1
    assert development["overall"]["citations"]["citation_precision"]["denominator"] == 1
    assert development["overall"]["runtime"]["p95_ms"] == 100
    assert reserved["overall"]["behavior"]["behavior_agreement"]["rate"] == 0.5
    assert reserved["overall"]["behavior"]["operational_failure_count"] == 1
    assert reserved["overall"]["runtime"]["observed_usd"] == "0.05"
    assert reserved["overall"]["runtime"]["p95_ms"] == 200
    assert set(reserved["by_language"]) == {"en", "fr"}
    french = reserved["by_language"]["fr"]
    assert french["runtime"]["attempt_count"] == 1
    assert french["runtime"]["failure_latencies"] == [
        {"question_id": "reserved-002", "elapsed_ms": 900}
    ]
    assert french["facts"]["required_fact_completeness"]["denominator"] == 1
    assert french["citations"]["citation_precision"]["rate"] is None
    assert set(reserved["by_category"]) == {"answerable", "out-of-domain"}
    assert (
        reserved["by_category"]["out-of-domain"]["behavior"]["abstention_recall"][
            "rate"
        ]
        == 1
    )
    assert reserved["by_category"]["out-of-domain"]["runtime"]["observed_usd"] == "0.02"
    assert (ledger, attempts) == before


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("plan_fingerprint", "other-plan"),
        ("split", "development"),
        ("language", "en"),
        ("category", "ambiguous"),
        ("expected_behavior", "abstain"),
        ("status", "completed"),
    ],
)
def test_rejects_attempts_that_disagree_with_the_review(report_inputs, field, value):
    ledger, attempts = report_inputs
    attempts[0][field] = value

    with pytest.raises(ValueError):
        build_answer_metrics_report(ledger, attempts)


@pytest.mark.parametrize(
    "problem",
    ["missing_attempt", "extra_attempt", "duplicate_attempt", "duplicate_review"],
)
def test_requires_a_one_to_one_match(report_inputs, problem):
    ledger, attempts = report_inputs
    if problem == "missing_attempt":
        attempts.pop()
    elif problem == "extra_attempt":
        attempts.append({**attempts[0], "question_id": "unexpected"})
    elif problem == "duplicate_attempt":
        attempts.append(deepcopy(attempts[0]))
    else:
        ledger["records"].append(deepcopy(ledger["records"][0]))

    with pytest.raises(ValueError):
        build_answer_metrics_report(ledger, attempts)


def test_rejects_an_unapproved_review_ledger(report_inputs):
    ledger, attempts = report_inputs
    ledger["review_state"] = "claim_transcription_draft"

    with pytest.raises(ValueError):
        build_answer_metrics_report(ledger, attempts)
