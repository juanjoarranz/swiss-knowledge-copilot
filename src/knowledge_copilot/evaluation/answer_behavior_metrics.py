def summarize_answer_behavior(records: list[dict]) -> dict:
    """Summarize behavior agreement, abstention quality, and operational failures.

    Args:
            records: Reviewed records with ``expected_behavior``, ``attempt_status``,
                    and a ``review`` containing ``observed_behavior`` and the boolean
                    ``behavior_agrees`` verdict.

    Returns:
            A dictionary containing ``behavior_agreement``, ``abstention_precision``,
            and ``abstention_recall``, each with ``numerator``, ``denominator``, and
            ``rate`` (None when the denominator is zero), plus an integer
            ``operational_failure_count``. Correct abstentions require expected
            ``abstain``, observed ``abstention``, and ``behavior_agrees`` equal to True.
            All records count toward agreement; operational failures remain in the
            recall denominator when abstention was expected.
    """
    agreement_count = 0
    correct_abstention_count = 0
    observed_abstention_count = 0
    expected_abstention_count = 0
    operational_failure_count = 0

    for record in records:
        review = record["review"]
        agrees = review["behavior_agrees"] is True
        expected_abstention = record["expected_behavior"] == "abstain"
        observed_abstention = review["observed_behavior"] == "abstention"

        # Reuse the recorded verdict without inferring agreement from labels.
        if agrees:
            agreement_count += 1

        if observed_abstention:
            observed_abstention_count += 1

        # Keep expected abstentions in recall even when the attempt failed.
        if expected_abstention:
            expected_abstention_count += 1

        # Agreement with a disclaimer alone does not make an abstention correct.
        if expected_abstention and observed_abstention and agrees:
            correct_abstention_count += 1

        if record["attempt_status"] == "operational_failure":
            operational_failure_count += 1

    reviewed_count = len(records)

    # Undefined rates remain None rather than implying measured zero quality.
    return {
        "behavior_agreement": {
            "numerator": agreement_count,
            "denominator": reviewed_count,
            "rate": agreement_count / reviewed_count if reviewed_count else None,
        },
        "abstention_precision": {
            "numerator": correct_abstention_count,
            "denominator": observed_abstention_count,
            "rate": (
                correct_abstention_count / observed_abstention_count
                if observed_abstention_count
                else None
            ),
        },
        "abstention_recall": {
            "numerator": correct_abstention_count,
            "denominator": expected_abstention_count,
            "rate": (
                correct_abstention_count / expected_abstention_count
                if expected_abstention_count
                else None
            ),
        },
        "operational_failure_count": operational_failure_count,
    }
