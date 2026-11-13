def summarize_answer_facts(records: list[dict]) -> dict:
    """Summarize required-fact coverage and fully correct answers for one group.

    Args:
            records: Reviewed records for a single evaluation group. Each record
                    contains ``category``, ``attempt_status``, and ``review`` with
                    ``fact_verdicts`` for every required fact and a ``claims`` list.

    Returns:
            A dictionary with ``required_fact_completeness`` and
            ``fully_correct_answer_rate``. Each metric contains ``numerator``,
            ``denominator``, and ``rate``; the rate is None for a zero denominator.
            Only answerable and multi-document questions are eligible. Operational
            failures still contribute their questions and required facts to the
            denominators, but cannot count as fully correct answers.
    """
    complete_fact_count = 0
    required_fact_count = 0
    fully_correct_answer_count = 0
    eligible_question_count = 0

    for record in records:
        if record["category"] not in {"answerable", "multi-document"}:
            continue

        review = record["review"]
        fact_verdicts = review["fact_verdicts"].values()
        complete_facts = sum(verdict == "complete" for verdict in fact_verdicts)

        # Count eligible questions and facts even when the attempt failed.
        eligible_question_count += 1
        required_fact_count += len(fact_verdicts)
        complete_fact_count += complete_facts

        # Complete fact coverage does not excuse an additional material error.
        has_material_error = any(
            claim["materially_incorrect"] is True for claim in review["claims"]
        )

        if (
            record["attempt_status"] == "completed"
            and complete_facts == len(fact_verdicts)
            and not has_material_error
        ):
            fully_correct_answer_count += 1

    return {
        "required_fact_completeness": {
            "numerator": complete_fact_count,
            "denominator": required_fact_count,
            "rate": (
                complete_fact_count / required_fact_count
                if required_fact_count
                else None
            ),
        },
        "fully_correct_answer_rate": {
            "numerator": fully_correct_answer_count,
            "denominator": eligible_question_count,
            "rate": (
                fully_correct_answer_count / eligible_question_count
                if eligible_question_count
                else None
            ),
        },
    }
