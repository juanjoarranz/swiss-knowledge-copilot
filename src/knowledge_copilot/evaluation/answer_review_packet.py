import json
from copy import deepcopy


def build_answer_review_packet(task: dict, recorded: dict) -> dict:
    """Place frozen annotations beside a recorded attempt for human review.

    Args:
            task: Task containing its split and frozen question annotation.
            recorded: Recorded attempt with question identity, plan fingerprint,
                    outcome and capture directory.

    Returns:
            An isolated, JSON-serializable ``answer-review-packet.v1`` dictionary.
            Operational failures retain their error without fabricating an answer
            or abstention. No correctness, citation support or behavior verdicts
            are assigned, and neither input is modified.

    Raises:
            ValueError: Question identities differ, required data is missing,
                    the attempt outcome is inconsistent or the packet is not
                    JSON-serializable.
    """
    if not isinstance(task, dict) or not isinstance(recorded, dict):
        raise ValueError(  # noqa: TRY004 - The packet contract requires ValueError.
            "Task and recorded attempt must be dictionaries."
        )

    try:
        question = task["question"]
        required_facts = question["required_facts"]

        # List equality preserves the frozen order, not just fact membership.
        identity = {
            "question_id": question["id"],
            "split": task["split"],
            "question": question["question"],
            "language": question["language"],
            "category": question["category"],
            "expected_behavior": question["expected_behavior"],
            "required_fact_ids": [fact["id"] for fact in required_facts],
        }

        for field, expected in identity.items():
            if recorded[field] != expected:
                raise ValueError(
                    f"Recorded attempt does not match frozen field: {field}."
                )

        status = recorded["status"]
        result = recorded["result"]
        error = recorded["error"]

        if status == "completed":
            if not isinstance(result, dict) or error is not None:
                raise ValueError("Completed attempt requires a result and no error.")

            answer = result["answer"]
            passages = result["passages"]
            quote_alignments = result["quote_alignments"]

            if (
                not isinstance(answer, dict)
                or not isinstance(passages, list)
                or not isinstance(quote_alignments, list)
            ):
                raise ValueError("Completed attempt has an invalid result payload.")

        elif status == "operational_failure":
            if result is not None or not isinstance(error, dict) or not error:
                raise ValueError("Operational failure requires an error and no result.")

            # A failed operation is not evidence that the corpus cannot answer.
            answer = None
            passages = []
            quote_alignments = []

        else:
            raise ValueError(f"Unknown attempt status: {status!r}.")

        packet = {
            "schema_version": "answer-review-packet.v1",
            "plan_fingerprint": recorded["plan_fingerprint"],
            **{
                field: value
                for field, value in identity.items()
                if field != "required_fact_ids"
            },
            "needs_legal_disclaimer": question["needs_legal_disclaimer"],
            "required_facts": required_facts,
            "attempt_status": status,
            "answer": answer,
            "passages": passages,
            "quote_alignments": quote_alignments,
            "error": error,
            "capture_dir": recorded["capture_dir"],
        }

        # Isolate all nested data and reject non-JSON values without coercion.
        packet = deepcopy(packet)
        json.dumps(packet, ensure_ascii=False, allow_nan=False)

    except (KeyError, TypeError) as exc:
        raise ValueError("Missing or invalid review packet data.") from exc

    return packet
