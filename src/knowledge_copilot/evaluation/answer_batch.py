import json
from pathlib import Path

from knowledge_copilot.evaluation.answer_workflow import run_answer_attempt
from knowledge_copilot.utils.fingerprint import canonical_sha256


def run_answer_batch(
    tasks,
    plan,
    *,
    output_dir,
    usage_path,
    answer,
    clock,
    claimed_at_utc,
    max_new_attempts,
    allow_recorded_failures=False,
    run_attempt=run_answer_attempt,
) -> dict:
    """Advance a frozen answer plan without repeating previously claimed calls.

    Args:
        tasks: Ordered tasks containing their split and question annotation.
        plan: Frozen plan with ordered question IDs, split counts and fingerprint.
        output_dir: Directory containing durable attempt claims and results.
        usage_path: Usage ledger forwarded to each new attempt.
        answer: Synchronous answer callable forwarded to the attempt runner.
        clock: Timing callable forwarded to the attempt runner.
        claimed_at_utc: UTC timestamp used to claim each new attempt.
        max_new_attempts: Nonnegative integer limiting new attempts in this batch.
        allow_recorded_failures: Skip verified previous operational failures when
            explicitly acknowledged. Defaults to blocking their continuation.
        run_attempt: Injected runner that claims, executes and persists a task.

    Returns:
        An ``answer-batch-progress.v1`` record with the plan fingerprint, status,
        total recorded count, new attempt count and next question ID. A new
        operational failure blocks the batch and leaves no next question ID.
        A fully recorded plan with acknowledged failures reports
        ``complete_with_failures`` instead of ``complete``.

    Raises:
        ValueError: Tasks differ from the plan order or splits, the attempt limit
            is invalid, or existing artifacts are invalid or outside the prefix.
        RuntimeError: An existing claim has no result or a previous attempt
            recorded an operational failure without explicit acknowledgement.
        OSError: Existing artifacts cannot be read or new artifacts cannot be
            persisted. Errors from the injected attempt runner propagate.

    Notes:
        All existing artifacts are checked before invoking the runner. Completed
        questions and acknowledged failures are skipped without invoking it.
        Claims without results always block continuation. Calls are sequential, with
        no retries, and this function must not run concurrently with another batch.
    """
    if type(max_new_attempts) is not int or max_new_attempts < 0:
        raise ValueError("max_new_attempts must be a nonnegative integer.")

    tasks = list(tasks)
    question_ids = [task["question"]["id"] for task in tasks]
    expected_splits = ["development"] * plan["split_counts"]["development"] + [
        "reserved"
    ] * plan["split_counts"]["reserved"]

    # Exact sequence equality protects the frozen order and split boundary.
    if (
        question_ids != plan["question_ids"]
        or len(tasks) != plan["question_count"]
        or len(set(question_ids)) != len(question_ids)
        or [task["split"] for task in tasks] != expected_splits
    ):
        raise ValueError("Task IDs and splits must match the exact plan order.")

    output_dir = Path(output_dir)
    usage_path = Path(usage_path)
    expected_names = {
        f"{question_id}.{kind}.json"
        for question_id in question_ids
        for kind in ("claim", "result")
    }

    # Reject artifacts from other questions rather than silently ignoring them.
    for pattern in ("*.claim.json", "*.result.json"):
        for artifact_path in output_dir.glob(pattern):
            if artifact_path.name not in expected_names:
                raise ValueError("Existing claim or result is outside the plan order.")

    recorded_count = 0
    missing_result = False
    previous_failure = False

    for task in tasks:
        question_id = task["question"]["id"]
        claim_path = output_dir / f"{question_id}.claim.json"
        result_path = output_dir / f"{question_id}.result.json"
        has_claim = claim_path.exists()
        has_result = result_path.exists()

        if has_claim and not has_result:
            raise RuntimeError(
                "Existing claim has no result; review before continuing."
            )

        if has_result and not has_claim:
            raise ValueError("Existing result has no matching claim.")

        if not has_result:
            missing_result = True
            continue

        if missing_result:
            raise ValueError("Existing result is outside the completed plan order.")

        # Bind each durable pair to this plan, split and exact frozen annotation.
        for artifact_path, schema in (
            (claim_path, "answer-attempt-claim.v1"),
            (result_path, "answer-attempt.v1"),
        ):
            try:
                with artifact_path.open("r", encoding="utf-8") as source:
                    artifact = json.load(source)
            except (ValueError, UnicodeError) as exc:
                raise ValueError(
                    f"Invalid claim or result: {artifact_path.name}."
                ) from exc

            expected_identity = {
                "schema_version": schema,
                "plan_fingerprint": plan["plan_fingerprint"],
                "question_id": question_id,
                "split": task["split"],
            }

            if artifact_path == claim_path:
                expected_identity["question_fingerprint"] = canonical_sha256(
                    task["question"]
                )

            if not isinstance(artifact, dict) or any(
                artifact.get(field) != value
                for field, value in expected_identity.items()
            ):
                raise ValueError(
                    f"Existing claim or result differs: {artifact_path.name}."
                )

        if artifact.get("status") not in ("completed", "operational_failure"):
            raise ValueError("Existing result has an invalid attempt status.")

        previous_failure |= artifact["status"] == "operational_failure"
        recorded_count += 1

    # Acknowledgement permits skipping verified failures, never repeating them.
    if previous_failure and not allow_recorded_failures:
        raise RuntimeError(
            "Previous operational failure requires review before resuming."
        )

    new_attempt_count = 0
    status = "paused"

    # Only the unrecorded suffix reaches the runner; completed calls are never replayed.
    for task in tasks[recorded_count:]:
        if new_attempt_count >= max_new_attempts:
            break

        record = run_attempt(
            task,
            plan,
            output_dir=output_dir,
            usage_path=usage_path,
            answer=answer,
            clock=clock,
            claimed_at_utc=claimed_at_utc,
        )
        recorded_count += 1
        new_attempt_count += 1

        if record["status"] == "operational_failure":
            status = "blocked"
            break

    if status != "blocked" and recorded_count == len(tasks):
        status = "complete_with_failures" if previous_failure else "complete"

    return {
        "schema_version": "answer-batch-progress.v1",
        "plan_fingerprint": plan["plan_fingerprint"],
        "status": status,
        "recorded_count": recorded_count,
        "new_attempt_count": new_attempt_count,
        "next_question_id": (
            question_ids[recorded_count] if status == "paused" else None
        ),
    }
