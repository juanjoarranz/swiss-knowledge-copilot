import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


def capture_attempt_usage(
    usage_path: Path,
    before_bytes: bytes,
    *,
    response_id: str | None,
) -> dict:
    """Capture API usage appended during a single answer attempt.

    Args:
        usage_path: Path to the JSON Lines API usage ledger.
        before_bytes: Exact ledger contents saved before the attempt.
        response_id: Successful response identifier, or None on failure.

    Returns:
        New records, their summed ``observed_usd`` as a decimal string,
        and the embedding and generation call counts. Estimated
        ``upper_bound`` costs are included without adjustment.

    Raises:
        ValueError: If the previous ledger contents changed, appended records
            or costs are invalid, multiple generation calls occurred, or the
            supplied response identifier does not match the generation record.
        OSError: If the ledger cannot be read, other than a missing file.
    """

    try:
        after_bytes = usage_path.read_bytes()
    except FileNotFoundError:
        after_bytes = b""

    # Verify the snapshot before attributing any appended usage to this attempt.
    if not after_bytes.startswith(before_bytes):
        raise ValueError("API usage ledger was truncated or rewritten")

    try:
        added_text = after_bytes[len(before_bytes) :].decode("utf-8")
    except UnicodeError as error:
        raise ValueError("Appended ledger records must contain valid UTF-8") from error

    records = []
    observed_usd = Decimal(0)
    embedding_call_count = 0
    generation_records = []

    # Parse only the suffix; historical records must not affect this total.
    for line in added_text.splitlines():
        if not line.strip():
            continue

        try:
            record = json.loads(line)
        except ValueError as error:
            raise ValueError("Invalid JSON in appended ledger record") from error

        if not isinstance(record, dict):
            raise ValueError(  # noqa: TRY004
                "Appended ledger record must be a JSON object"
            )

        operation = record.get("operation")
        if operation not in ("embedding", "generation"):
            raise ValueError("Unsupported operation in appended ledger record")

        raw_cost = record.get("cost_usd")
        if not isinstance(raw_cost, str):
            raise ValueError("Usage cost must be a decimal string")  # noqa: TRY004

        try:
            cost = Decimal(raw_cost)
        except InvalidOperation as error:
            raise ValueError("Usage cost must be a decimal string") from error

        if not cost.is_finite() or cost < 0:
            raise ValueError("Usage cost must be finite and non-negative")

        records.append(record)
        observed_usd += cost

        if operation == "embedding":
            embedding_call_count += 1
        else:
            generation_records.append(record)

    if len(generation_records) > 1:
        raise ValueError("An answer attempt may have at most one generation call")

    # A successful response must identify the attempt's sole generation call.
    if response_id is not None and (
        not generation_records
        or generation_records[0].get("response_id") != response_id
    ):
        raise ValueError("Generation usage does not match the response identifier")

    return {
        "records": records,
        "observed_usd": str(observed_usd),
        "embedding_call_count": embedding_call_count,
        "generation_call_count": len(generation_records),
    }
