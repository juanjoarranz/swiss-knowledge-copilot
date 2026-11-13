import json
import re
from pathlib import Path

from knowledge_copilot.utils.fingerprint import canonical_sha256


def claim_answer_attempt(
    output_dir: Path,
    task: dict,
    plan: dict,
    *,
    claimed_at_utc: str,
) -> Path:
    """Create an exclusive claim before executing a frozen question task.

    Args:
        output_dir: Directory in which attempt artifacts are stored.
        task: Task containing its split and complete question annotation.
        plan: Frozen plan with ordered question IDs and split counts.
        claimed_at_utc: UTC timestamp to record in the claim.

    Returns:
        Path to the newly created ``<question_id>.claim.json`` file.

    Raises:
        ValueError: The question ID is unsafe or outside its declared split,
            or the claim contains non-finite JSON numbers.
        TypeError: The annotation or claim cannot be serialized as JSON.
        FileExistsError: A claim already exists for this question.
        OSError: The directory or claim cannot be created or written.

    Notes:
        Call this function before executing the question. An existing claim
        requires human review before any repeat attempt, even without a result.
    """
    question = task["question"]
    question_id = question["id"]
    split = task["split"]

    # Restrict IDs to filename-safe characters on both Windows and POSIX.
    if (
        not isinstance(question_id, str)
        or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", question_id) is None
    ):
        raise ValueError("Question ID must be a safe filename component.")

    if split not in ("development", "reserved"):
        raise ValueError("Question split must be development or reserved.")

    # Plan IDs are ordered by split; membership alone cannot establish the split.
    development_count = plan["split_counts"]["development"]
    start = 0 if split == "development" else development_count
    end = start + plan["split_counts"][split]

    if question_id not in plan["question_ids"][start:end]:
        raise ValueError("Question ID does not belong to the declared plan split.")

    claim = {
        "schema_version": "answer-attempt-claim.v1",
        "plan_fingerprint": plan["plan_fingerprint"],
        "question_id": question_id,
        "split": split,
        "question_fingerprint": canonical_sha256(question),
        "claimed_at_utc": claimed_at_utc,
    }
    payload = json.dumps(claim, ensure_ascii=False, indent=2, allow_nan=False)
    claim_path = output_dir / f"{question_id}.claim.json"

    output_dir.mkdir(parents=True, exist_ok=True)

    # Exclusive creation rejects repeat claims without a racy existence check.
    with claim_path.open("x", encoding="utf-8") as output:
        output.write(payload)

    return claim_path


def write_answer_attempt(claim_path: Path, record: dict) -> Path:
    """Persist one matching attempt result without removing its original claim.

    Args:
        claim_path: Existing claim returned by ``claim_answer_attempt``.
        record: Completed or operational-failure attempt record to persist.

    Returns:
        Path to the newly created ``<question_id>.result.json`` file.

    Raises:
        ValueError: Record identity differs from the claim, JSON is malformed,
            or the record contains non-finite numbers.
        TypeError: The record cannot be serialized as JSON.
        FileExistsError: A result already exists for this question.
        OSError: The claim cannot be read or the result cannot be written.

    Notes:
        The claim is retained even if serialization or writing fails, making
        potentially interrupted attempts visible for review before repetition.
    """
    with claim_path.open("r", encoding="utf-8") as source:
        claim = json.load(source)

    for field in ("plan_fingerprint", "question_id", "split"):
        if record.get(field) != claim[field]:
            raise ValueError(f"Answer attempt {field} does not match the claim.")

    # Serialize first so invalid records cannot leave an empty result artifact.
    payload = json.dumps(record, ensure_ascii=False, indent=2, allow_nan=False)
    result_path = claim_path.with_name(
        claim_path.name.removesuffix(".claim.json") + ".result.json"
    )

    # Keep the claim as the audit trail for both successes and operational errors.
    with result_path.open("x", encoding="utf-8") as output:
        output.write(payload)

    return result_path
