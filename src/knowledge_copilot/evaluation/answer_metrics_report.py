from knowledge_copilot.evaluation.answer_behavior_metrics import (
    summarize_answer_behavior,
)
from knowledge_copilot.evaluation.answer_citation_metrics import (
    summarize_answer_citations,
)
from knowledge_copilot.evaluation.answer_fact_metrics import summarize_answer_facts
from knowledge_copilot.evaluation.answer_runtime_metrics import summarize_answer_runtime


def build_answer_metrics_report(ledger: dict, attempts: list[dict]) -> dict:
    """Build grouped answer metrics from approved reviews and matching attempts.

    Args:
            ledger: Approved ``answer-review-ledger.v1`` dictionary containing a
                    ``plan_fingerprint`` and reviewed ``records``.
            attempts: Original attempt records, in any order, with exactly one record
                    per reviewed ``question_id`` and the ledger's plan fingerprint.

    Returns:
            An ``answer-metrics-report.v1`` dictionary with ``plan_fingerprint`` and
            ``by_split``. Each split contains ``overall``, ``by_language``, and
            ``by_category`` groups with facts, citations, behavior, and runtime
            summaries. Metric numerators and denominators are preserved unchanged;
            runtime uses original attempts, including operational failures. Neither
            input is modified.

    Raises:
            ValueError: If the ledger is not approved or has an unsupported schema,
                    input containers or IDs are invalid, IDs are duplicated or unmatched,
                    plan fingerprints differ, or paired metadata or statuses disagree.
    """
    if not isinstance(ledger, dict):
        raise ValueError("The review ledger must be a dictionary.")  # noqa: TRY004

    if ledger.get("schema_version") != "answer-review-ledger.v1":
        raise ValueError("Expected an answer-review-ledger.v1 ledger.")

    if ledger.get("review_state") != "approved":
        raise ValueError("The review ledger must be approved.")

    plan_fingerprint = ledger.get("plan_fingerprint")

    if not isinstance(plan_fingerprint, str) or not plan_fingerprint:
        raise ValueError("The ledger must have a nonempty plan_fingerprint.")

    records = ledger.get("records")

    if not isinstance(records, list) or not isinstance(attempts, list):
        raise ValueError(  # noqa: TRY004
            "Reviewed records and original attempts must be lists."
        )

    def index_by_question_id(entries: list[dict], label: str) -> dict[str, dict]:
        indexed = {}

        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError(f"Each {label} must be a dictionary.")  # noqa: TRY004

            question_id = entry.get("question_id")

            if not isinstance(question_id, str) or not question_id:
                raise ValueError(f"Each {label} must have a nonempty question_id.")

            if question_id in indexed:
                raise ValueError(f"Duplicate {label} question_id: {question_id}.")

            indexed[question_id] = entry

        return indexed

    # Reject duplicates before indexing can silently overwrite a record.
    reviews_by_id = index_by_question_id(records, "review")
    attempts_by_id = index_by_question_id(attempts, "attempt")

    if reviews_by_id.keys() != attempts_by_id.keys():
        missing_ids = sorted(reviews_by_id.keys() - attempts_by_id.keys())
        extra_ids = sorted(attempts_by_id.keys() - reviews_by_id.keys())
        raise ValueError(
            f"Attempt IDs do not match reviews: missing={missing_ids}, extra={extra_ids}."
        )

    # Validate every pair before computing any metrics or grouping metadata.
    for question_id, record in reviews_by_id.items():
        attempt = attempts_by_id[question_id]

        if attempt.get("plan_fingerprint") != plan_fingerprint:
            raise ValueError(f"Plan fingerprint mismatch for {question_id}.")

        for field in ("split", "language", "category", "expected_behavior"):
            reviewed_value = record.get(field)

            if (
                not isinstance(reviewed_value, str)
                or not reviewed_value
                or attempt.get(field) != reviewed_value
            ):
                raise ValueError(f"Invalid or mismatched {field} for {question_id}.")

        attempt_status = record.get("attempt_status")

        if (
            not isinstance(attempt_status, str)
            or not attempt_status
            or attempt.get("status") != attempt_status
        ):
            raise ValueError(f"Invalid or mismatched attempt status for {question_id}.")

    def summarize_group(group_records: list[dict]) -> dict:
        # Select runtime inputs by the same IDs, never by input-list position.
        group_attempts = [
            attempts_by_id[record["question_id"]] for record in group_records
        ]

        return {
            "facts": summarize_answer_facts(group_records),
            "citations": summarize_answer_citations(group_records),
            "behavior": summarize_answer_behavior(group_records),
            "runtime": summarize_answer_runtime(group_attempts),
        }

    by_split = {}

    for split in sorted({record["split"] for record in records}):
        split_records = [record for record in records if record["split"] == split]
        split_report = {"overall": summarize_group(split_records)}

        # Only emit language and category slices present within this split.
        for field, group_name in (
            ("language", "by_language"),
            ("category", "by_category"),
        ):
            split_report[group_name] = {
                value: summarize_group(
                    [record for record in split_records if record[field] == value]
                )
                for value in sorted({record[field] for record in split_records})
            }

        by_split[split] = split_report

    return {
        "schema_version": "answer-metrics-report.v1",
        "plan_fingerprint": plan_fingerprint,
        "by_split": by_split,
    }
