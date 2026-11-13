from copy import deepcopy


def execute_answer_task(
    task: dict,
    plan: dict,
    *,
    answer,
    clock,
) -> dict:
    """Execute one answer call and return an isolated, in-memory attempt record.

    Args:
        task: Question task containing its split and frozen question annotation.
        plan: Frozen plan containing its fingerprint, retrieval settings and
            generation output limit.
        answer: Callable accepting the question text and explicit answer settings.
        clock: Callable returning elapsed-time ticks in seconds, read twice.

    Returns:
        An ``answer-attempt.v1`` record with question identity and elapsed
        milliseconds. Successful results are deep-copied. Call or identity
        errors are recorded as operational failures, never as abstentions.
        No retries or file writes are performed, and inputs are not modified.
    """
    question = task["question"]
    retrieval = plan["retrieval"]
    status = "completed"
    result = None
    error = None

    started_at = clock()

    try:
        # Forward the frozen settings explicitly; do not retry this attempt.
        generated = answer(
            question["question"],
            language=question["language"],
            strategy=retrieval["strategy"],
            retrieval_path=retrieval["path"],
            doc_id=retrieval["doc_id"],
            source_language=retrieval["source_language"],
            publisher=retrieval["publisher"],
            max_output_tokens=plan["generation"]["max_output_tokens"],
        )

        # Reject a response associated with different question text or language.
        if (
            generated["question"] != question["question"]
            or generated["language"] != question["language"]
        ):
            raise ValueError("Answer result does not match the task question.")

        result = deepcopy(generated)

    except Exception as exc:  # noqa: BLE001 - Record arbitrary answer-call failures.
        # Operational errors carry no answer and say nothing about corpus support.
        status = "operational_failure"
        error = {"class": type(exc).__name__, "message": str(exc)}

    finally:
        finished_at = clock()

    return {
        "schema_version": "answer-attempt.v1",
        "plan_fingerprint": plan["plan_fingerprint"],
        "question_id": question["id"],
        "split": task["split"],
        "category": question["category"],
        "expected_behavior": question["expected_behavior"],
        "required_fact_ids": deepcopy(
            [fact["id"] for fact in question["required_facts"]]
        ),
        "status": status,
        "result": result,
        "error": error,
        "elapsed_ms": (finished_at - started_at) * 1000,
    }
