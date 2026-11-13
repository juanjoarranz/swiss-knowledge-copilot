from copy import deepcopy


def build_answer_review_ledger(
    packets: list[dict], reviews: list[dict], plan_fingerprint: str
) -> dict:
    """Link human reviews to their original attempts without assigning metrics.

    Args:
        packets: Review packets containing frozen facts and recorded answers.
        reviews: Human verdicts, in any order, with one review per question.
        plan_fingerprint: Plan identity required on every packet and review.

    Returns:
        An ``answer-review-ledger.v1`` dictionary in packet order, containing
        attempt metadata and a deep copy of each corresponding review.
        Neither input is modified.

    Raises:
        ValueError: Required data is missing or malformed, question identities
            or plans do not match, or review verdicts are inconsistent with
            the frozen facts, delivered claims or attempt outcome.
    """
    if not isinstance(packets, list) or not isinstance(reviews, list):
        raise ValueError(  # noqa: TRY004 - The ledger contract requires ValueError.
            "Packets and reviews must be lists."
        )

    try:
        reviews_by_id = {}

        # Review order is independent of the original attempt order.
        for review in reviews:
            question_id = review["question_id"]

            if not isinstance(question_id, str) or not question_id:
                raise ValueError("Review question IDs must be nonempty strings.")

            if question_id in reviews_by_id:
                raise ValueError(f"Duplicate review for question: {question_id}.")

            if review["plan_fingerprint"] != plan_fingerprint:
                raise ValueError(f"Review plan mismatch for question: {question_id}.")

            reviews_by_id[question_id] = review

        records = []
        packet_ids = set()

        for packet in packets:
            question_id = packet["question_id"]

            if not isinstance(question_id, str) or not question_id:
                raise ValueError("Packet question IDs must be nonempty strings.")

            if question_id in packet_ids:
                raise ValueError(f"Duplicate packet for question: {question_id}.")

            packet_ids.add(question_id)

            if packet["plan_fingerprint"] != plan_fingerprint:
                raise ValueError(f"Packet plan mismatch for question: {question_id}.")

            review = reviews_by_id[question_id]
            required_facts = packet["required_facts"]
            fact_verdicts = review["fact_verdicts"]
            reviewed_claims = review["claims"]

            if not isinstance(required_facts, list) or not isinstance(
                fact_verdicts, dict
            ):
                raise ValueError(  # noqa: TRY004 - The contract requires ValueError.
                    "Required facts or fact verdicts have invalid data."
                )

            required_fact_ids = {fact["id"] for fact in required_facts}

            if set(fact_verdicts) != required_fact_ids:
                raise ValueError("Fact verdicts must match the required fact IDs.")

            if any(
                verdict not in {"complete", "partial", "missing", "incorrect"}
                for verdict in fact_verdicts.values()
            ):
                raise ValueError("Unknown fact verdict.")

            if not isinstance(reviewed_claims, list):
                raise ValueError(  # noqa: TRY004 - The contract requires ValueError.
                    "Reviewed claims must be a list."
                )

            if packet["attempt_status"] == "operational_failure":
                # A rejected draft cannot contribute facts or delivered claims.
                if (
                    any(verdict != "missing" for verdict in fact_verdicts.values())
                    or reviewed_claims
                    or review["observed_behavior"] != "operational_failure"
                    or review["behavior_agrees"] is not False
                ):
                    raise ValueError("Operational failure review credits an answer.")

            elif packet["attempt_status"] == "completed":
                delivered_claims = packet["answer"]["claims"]

                if not isinstance(delivered_claims, list):
                    raise ValueError("Delivered claims must be a list.")

                for claim in reviewed_claims:
                    claim_index = claim["claim_index"]

                    # bool subclasses int; split claims may reuse a valid index.
                    if (
                        isinstance(claim_index, bool)
                        or not isinstance(claim_index, int)
                        or not 0 <= claim_index < len(delivered_claims)
                    ):
                        raise ValueError(
                            "Claim index must reference a delivered claim."
                        )

                    if (claim["usable"] is True or claim["entailed"] is True) and claim[
                        "cited"
                    ] is not True:
                        raise ValueError("Usable or entailed claims must be cited.")

            else:
                raise ValueError(
                    f"Unknown attempt status: {packet['attempt_status']!r}."
                )

            records.append(
                {
                    **{
                        field: packet[field]
                        for field in (
                            "question_id",
                            "split",
                            "language",
                            "category",
                            "expected_behavior",
                            "attempt_status",
                        )
                    },
                    "review": deepcopy(review),
                }
            )

        if set(reviews_by_id) != packet_ids:
            raise ValueError("Review question IDs must match packet question IDs.")

    except (KeyError, TypeError) as exc:
        raise ValueError("Missing or invalid review ledger data.") from exc

    return {
        "schema_version": "answer-review-ledger.v1",
        "plan_fingerprint": plan_fingerprint,
        "records": records,
    }
