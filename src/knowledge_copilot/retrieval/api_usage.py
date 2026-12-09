import json
import os
import warnings
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_USD_PER_MILLION = Decimal("0.02")
PRICE_CHECKED_ON = "2026-10-01"
PRICE_SOURCE = "https://developers.openai.com/api/docs/models/text-embedding-3-small"

PHASE_BUDGET_USD = Decimal(40)
WARNING_THRESHOLD_USD = Decimal(30)
FINAL_RESERVE_USD = Decimal(10)


def embedding_cost_usd(input_tokens: int) -> Decimal:
    """Compute the USD cost of embedding a number of input tokens.

    Multiply the token count by the per-million-token price of the
    embedding model and return the result as a ``Decimal``.

    Args:
        input_tokens: Number of tokens to price. Must be a non-negative
            integer; booleans are rejected.

    Returns:
        The estimated cost in USD as a ``Decimal``.

    Raises:
        ValueError: If ``input_tokens`` is negative, a boolean, or not an
            integer.
    """

    if (
        isinstance(input_tokens, bool)
        or not isinstance(input_tokens, int)
        or input_tokens < 0
    ):
        raise ValueError("Invalid input tokens")

    return input_tokens * EMBEDDING_USD_PER_MILLION / 1_000_000


def ensure_budget(
    spent_usd: Decimal,
    estimated_usd: Decimal,
    final_evaluation: bool = False,
) -> None:
    """Enforce the embedding spending budget for the current phase.

    Validate that both amounts are finite and non-negative, then compare
    the projected total (spent plus estimated) against the applicable
    limit. A warning is emitted once projected spending reaches the
    warning threshold. The hard limit is the full phase budget during
    final evaluation, and the phase budget minus the final reserve
    otherwise.

    Args:
        spent_usd: Amount already spent, in USD.
        estimated_usd: Additional amount estimated for the pending work,
            in USD.
        final_evaluation: When True, enforce the full phase budget
            instead of the phase budget minus the final reserve.
            Defaults to False.

    Returns:
        None.

    Raises:
        ValueError: If either amount is not finite or is negative.
        RuntimeError: If the projected total exceeds the applicable
            limit.
    """

    for amount in (spent_usd, estimated_usd):
        if not amount.is_finite() or amount < 0:
            raise ValueError("Amounts must be finite and non-negative.")

    projected = spent_usd + estimated_usd
    if projected >= WARNING_THRESHOLD_USD:
        warnings.warn(
            f"Budget warning: Projected spending has reached {WARNING_THRESHOLD_USD}",
            category=UserWarning,
            stacklevel=2,
        )

    limit = (
        PHASE_BUDGET_USD if final_evaluation else PHASE_BUDGET_USD - FINAL_RESERVE_USD
    )

    if projected > limit:
        raise RuntimeError(f"Budget limit of {limit} USD exceeded.")


def _validate_usage_record(record: object) -> Decimal:
    """Validate a single usage record against the ``api-usage.v1`` schema.

    The record must be a JSON object whose required fields are
    non-empty strings, the schema version must be recognized, and the
    cost must be a finite, non-negative decimal string.

    Args:
        record: The usage record to validate.

    Returns:
        The recorded cost in USD as a ``Decimal``.

    Raises:
        TypeError: If the record is not a JSON object.
        ValueError: If a required field is missing or empty, the schema
            version or cost basis is unrecognized, or the cost is not a
            finite, non-negative decimal string.
    """
    if not isinstance(record, dict):
        raise TypeError("Usage record must be a JSON object")

    for field in (
        "schema_version",
        "call_id",
        "operation",
        "model",
        "cost_usd",
        "cost_basis",
    ):
        value = record.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Usage field {field!r} must be a non-empty string")

    if record["schema_version"] != "api-usage.v1":
        raise ValueError("Unrecognized usage schema version")

    if record["cost_basis"] not in ("provider_tokens", "upper_bound"):
        raise ValueError("Unrecognized cost basis")

    try:
        cost = Decimal(record["cost_usd"])
    except InvalidOperation as error:
        raise ValueError("Cost must be a decimal string") from error

    if not cost.is_finite() or cost < 0:
        raise ValueError("Cost must be finite and non-negative")
    return cost


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"Invalid JSON constant: {value}")


def _read_usage_records(path: Path) -> tuple[Decimal, set[str]]:
    """Read and validate all usage records from a JSON Lines file.

    Each non-empty line must be a JSON object conforming to the
    ``api-usage.v1`` schema. The total cost of all records is
    accumulated and the set of seen ``call_id`` values is collected to
    detect duplicates. A missing file is treated as an empty ledger.

    Args:
        path: Path to the JSON Lines usage ledger file.

    Returns:
        A tuple of the total accumulated cost in USD as a ``Decimal``
        and the set of ``call_id`` strings seen so far.

    Raises:
        ValueError: If the file contains invalid UTF-8, a line is not
            valid JSON or a valid usage record, or a duplicate
            ``call_id`` is encountered.
    """
    total = Decimal(0)
    call_ids: set[str] = set()
    try:
        stream = path.open("r", encoding="utf-8")
    except FileNotFoundError:
        return total, call_ids

    try:
        with stream:
            for line_number, line in enumerate(stream, start=1):
                try:
                    record = json.loads(line, parse_constant=_reject_json_constant)
                    cost = _validate_usage_record(record)
                    call_id = record["call_id"]
                    if call_id in call_ids:
                        raise ValueError(f"Duplicate call_id: {call_id!r}")

                except (TypeError, ValueError) as error:
                    raise ValueError(
                        f"Invalid usage record on line {line_number}: {error}"
                    ) from error

                call_ids.add(call_id)
                total += cost

    except UnicodeError as error:
        raise ValueError("Usage file must contain valid UTF-8") from error

    return total, call_ids


def append_usage_record(path: Path, record: dict[str, object]) -> None:
    """Validate and append a usage record to a JSON Lines ledger.

    Existing records are validated before appending, and duplicate call IDs
    are rejected. Create parent directories as needed and flush the record
    to disk before returning.

    Args:
        path: Path to the usage ledger file.
        record: Usage record conforming to the ``api-usage.v1`` schema.

    Raises:
        TypeError: If the record is not a JSON object.
        ValueError: If the record or existing ledger is invalid, or its
            ``call_id`` is already present.
        OSError: If the ledger cannot be read or written.
    """
    recorded_cost = _validate_usage_record(record)

    usage = _request_usage.get()
    if usage is not None:
        if usage.pending_calls <= 0:
            usage.has_uncertain_cost = True
            raise RuntimeError("Usage record has no pending provider call")

        usage.pending_calls -= 1
        if record["cost_basis"] == "provider_tokens":
            usage.confirmed_usd += recorded_cost
        else:
            usage.has_uncertain_cost = True
        return

    serialized = json.dumps(record, allow_nan=False, separators=(",", ":"))

    _, call_ids = _read_usage_records(path)

    if record["call_id"] in call_ids:
        raise ValueError(f"Duplicate call_id: {record['call_id']!r}")

    needs_newline = False
    if path.exists():
        with path.open("rb") as stream:
            if stream.seek(0, os.SEEK_END) > 0:
                stream.seek(-1, os.SEEK_END)
                needs_newline = stream.read(1) != b"\n"

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        if needs_newline:
            stream.write("\n")
        stream.write(serialized + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def read_budget_total_usd(path: Path) -> Decimal:
    """Compute the total recorded API spend from the usage ledger.

    Inside a :func:`capture_request_usage` context, the confirmed cost
    accumulated by the request tracker is returned and the ledger is not
    read. Otherwise, the JSON Lines usage ledger is read, every record
    is validated, and the sum of all recorded costs is returned. A
    missing file is treated as an empty ledger, yielding a total of zero.

    Args:
        path: Path to the JSON Lines usage ledger file.

    Returns:
        The total accumulated cost in USD as a ``Decimal``.

    Raises:
        ValueError: If the file contains invalid UTF-8, a line is not
            valid JSON or a valid usage record, or a duplicate
            ``call_id`` is encountered.
    """

    usage = _request_usage.get()
    if usage is not None:
        return usage.confirmed_usd

    total, _ = _read_usage_records(path)
    return total


@dataclass
class RequestUsage:
    """Track API usage accumulated during a single request.

    Attributes:
        confirmed_usd: Cost in USD confirmed by provider token
            accounting for completed calls.
        pending_calls: Number of provider calls that have started but
            have not been recorded yet.
        has_uncertain_cost: Whether any recorded call used an upper
            bound cost basis, making the total cost uncertain.
    """

    confirmed_usd: Decimal = Decimal(0)
    pending_calls: int = 0
    has_uncertain_cost: bool = False

    def confirmed_cost_usd(self) -> Decimal | None:
        """Return the confirmed cost of the request, if it is known.

        The cost is only known when no provider call is still pending
        and no call was billed using an upper bound cost basis.

        Returns:
            The confirmed cost in USD as a ``Decimal``, or ``None`` if
            the total cost is still uncertain.
        """
        if self.pending_calls or self.has_uncertain_cost:
            return None
        return self.confirmed_usd


_request_usage: ContextVar[RequestUsage | None] = ContextVar(
    "request_usage", default=None
)


@contextmanager
def capture_request_usage():
    """Capture API usage for the duration of a request context.

    A fresh :class:`RequestUsage` tracker is stored in the current
    context and yielded to the caller. Usage recorded inside the
    context is attributed to the tracker; the previous context value is
    restored on exit.

    Yields:
        The :class:`RequestUsage` tracker for the current request.
    """
    usage = RequestUsage()
    token = _request_usage.set(usage)
    try:
        yield usage
    finally:
        _request_usage.reset(token)


def mark_usage_call_started():
    """Record that a provider API call has started.

    Increments the pending call counter of the tracker bound to the
    current context, if any. Calls made outside a
    :func:`capture_request_usage` context are ignored.
    """
    usage = _request_usage.get()
    if usage is not None:
        usage.pending_calls += 1
