from knowledge_copilot.evaluation.answer_review_packet import build_answer_review_packet


def build_answer_review_packets(
    tasks: list[dict], recorded_attempts: list[dict], plan_fingerprint: str
) -> list[dict]:
    """Build an isolated review queue in frozen task order.

    Args:
            tasks: Frozen tasks containing their question annotations.
            recorded_attempts: Recorded attempts, in any order, including operational
                    failures.
            plan_fingerprint: Expected fingerprint shared by every recorded attempt.

    Returns:
            One independent review packet per task, in the original task order.
            Neither input nor its nested data is modified or shared with the packets.

    Raises:
            ValueError: Question IDs are invalid or duplicated, records are missing
                    or extra, a plan fingerprint differs, or packet data is invalid.
    """
    try:
        question_ids = [task["question"]["id"] for task in tasks]

        if any(
            not isinstance(question_id, str) or not question_id
            for question_id in question_ids
        ):
            raise ValueError("Task question IDs must be nonempty strings.")

        requested_ids = set(question_ids)

        if len(requested_ids) != len(question_ids):
            raise ValueError("Duplicate task question IDs.")

        # Index attempts once so their arrival order cannot affect review order.
        records_by_id = {}

        for recorded in recorded_attempts:
            question_id = recorded["question_id"]

            if not isinstance(question_id, str) or not question_id:
                raise ValueError("Recorded question IDs must be nonempty strings.")

            if question_id in records_by_id:
                raise ValueError(f"Duplicate recorded question ID: {question_id}.")

            if recorded["plan_fingerprint"] != plan_fingerprint:
                raise ValueError("Recorded attempt has a different plan fingerprint.")

            records_by_id[question_id] = recorded

        # Reject incomplete or expanded queues before constructing any packets.
        if requested_ids != set(records_by_id):
            raise ValueError("Missing or extra recorded question IDs.")

    except (KeyError, TypeError) as exc:
        raise ValueError("Missing or invalid review queue data.") from exc

    # The packet builder deep-copies nested data and preserves failure outcomes.
    return [
        build_answer_review_packet(task, records_by_id[question_id])
        for task, question_id in zip(tasks, question_ids, strict=True)
    ]
