from pathlib import Path

from knowledge_copilot.evaluation.answer_attempt import execute_answer_task
from knowledge_copilot.evaluation.answer_capture import wrap_answer_with_capture
from knowledge_copilot.evaluation.answer_store import (
    claim_answer_attempt,
    write_answer_attempt,
)
from knowledge_copilot.evaluation.answer_usage import capture_attempt_usage


def run_answer_attempt(
    task: dict,
    plan: dict,
    *,
    output_dir: Path,
    usage_path: Path,
    answer,
    clock,
    claimed_at_utc: str,
) -> dict:
    """Claim, execute and persist one answer attempt with captures and usage.

    Args:
        task: Task containing its split and frozen question annotation.
        plan: Frozen plan defining question identity and answer settings.
        output_dir: Directory for the claim, captures and attempt result.
        usage_path: API usage ledger whose appended entries are attributed.
        answer: Synchronous answer callable, invoked once without retries.
        clock: Callable returning elapsed-time ticks in seconds.
        claimed_at_utc: UTC timestamp to retain in the exclusive claim.

    Returns:
        The persisted attempt record, including question text, language,
        attributed usage, zero retries and the capture directory name.
        Provider errors are retained as operational failures.

    Raises:
        FileExistsError: A claim, capture directory or output already exists.
        ValueError: The claim, usage attribution or result is invalid,
            including missing usage for an identified successful response.
        TypeError: The claim or result cannot be serialized as JSON.
        OSError: Attempt artifacts or the usage ledger cannot be accessed.

    Notes:
        Claims and captures remain available if usage attribution fails.
        Such errors propagate without writing a result or repeating the call.
        Calls must not run concurrently because capture patches module globals
        and usage attribution relies on an isolated ledger suffix.
    """
    # Reserve the question before any call; an existing claim blocks retries.
    claim_path = claim_answer_attempt(
        output_dir, task, plan, claimed_at_utc=claimed_at_utc
    )

    try:
        before_bytes = usage_path.read_bytes()
    except FileNotFoundError:
        before_bytes = b""

    capture_dir = output_dir / task["question"]["id"]
    capture_dir.mkdir()

    # Retain pipeline evidence while the executor records provider failures.
    captured_answer = wrap_answer_with_capture(answer, capture_dir)
    record = execute_answer_task(task, plan, answer=captured_answer, clock=clock)

    result = record["result"]
    response_id = (
        result.get("generation", {}).get("response_id") if result is not None else None
    )

    # Attribution must succeed before a durable result can appear valid.
    usage = capture_attempt_usage(usage_path, before_bytes, response_id=response_id)

    record.update(
        {
            "question": task["question"]["question"],
            "language": task["question"]["language"],
            "usage": usage,
            "retry_count": 0,
            "capture_dir": capture_dir.name,
        }
    )

    write_answer_attempt(claim_path, record)

    return record
