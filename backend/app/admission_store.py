from collections.abc import Callable
from datetime import datetime
from typing import Any

from azure.core import MatchConditions
from azure.core.exceptions import AzureError
from azure.data.tables import TableTransactionError, UpdateMode

from backend.app.admission import UsageState, reserve_usage
from knowledge_copilot.utils.conversions import to_utc
from knowledge_copilot.utils.validations import (
    validate_int_notboolean_notnegative,
    validate_int_notboolean_positive,
)

MAX_ATTEMPTS = 3


class AdmissionUnavailable(Exception):
    """Raised when the admission store cannot safely verify or commit a reservation."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


class AdmissionSuspended(AdmissionUnavailable):
    """Raised when an operator has suspended new paid requests."""


class TableAdmissionStore:
    """Azure Table Storage-backed store for atomic quota reservations.

    Coordinates concurrent callers against a single shared ``state`` row per
    partition using optimistic concurrency (ETags) and entity-group
    transactions.
    """

    def __init__(
        self,
        table: Any,
        *,
        partition_key: str,
        clock: Callable[[], datetime],
    ) -> None:
        """Initialize the admission store.

        Args:
            table: Azure Table Storage client (or compatible test double)
                exposing ``get_entity`` and ``submit_transaction``.
            partition_key: Partition key shared by the ``state`` row and all
                ``reservation-<request_id>`` rows so they can commit atomically
                in a single Table transaction.
            clock: Callable returning the current timezone-aware ``datetime``.
        """
        self.table = table
        self.partition_key = partition_key
        self.clock = clock

    def _read_state(self) -> tuple[UsageState, str, bool]:
        """Read and validate the shared ``state`` row, its ETag and its flag.

        Returns:
            A ``(usage_state, etag, suspended)`` tuple representing the current
            persisted usage counters, the concrete ETag required for optimistic
            concurrency on the next update, and the ``suspended`` boolean
            indicating whether admission is currently suspended.

        Raises:
            AdmissionUnavailable: If the row is missing, unreadable, has an
                empty/wildcard ETag, or contains invalid counter/timestamp data.
        """
        try:
            entity = self.table.get_entity(
                partition_key=self.partition_key,
                row_key="state",
            )
            # Reject missing, blank, or wildcard ("*") ETags so the subsequent
            # conditional update cannot bypass optimistic concurrency control.
            etag = entity.metadata["etag"]
            if not isinstance(etag, str) or etag.strip() in {"", "*"}:
                raise ValueError("Invalid usage state ETag")

            suspended = entity["suspended"]
            if not isinstance(suspended, bool):
                raise TypeError("Suspended must be a boolean")

            counters = {
                "minute_requests": entity["minute_requests"],
                "day_requests": entity["day_requests"],
                "monthly_committed_micros": entity["monthly_committed_micros"],
            }
            for name, value in counters.items():
                validate_int_notboolean_notnegative(
                    value, f"{name} must be a non-negative integer"
                )

            # Initial state stores "" for last_admitted_at only when all
            # counters are zero; any other timestamp must be timezone-aware ISO.
            timestamp = entity["last_admitted_at"]
            if not isinstance(timestamp, str):
                raise TypeError("Usage state timestamp must be a string")
            if timestamp == "":
                if any(counters.values()):
                    raise ValueError("Empty timestamp requires zero counters")
                last_admitted_at = None
            else:
                last_admitted_at = datetime.fromisoformat(timestamp)
                if last_admitted_at.utcoffset() is None:
                    raise ValueError("Usage state timestamp must include a timezone")

            return (
                UsageState(last_admitted_at=last_admitted_at, **counters),
                etag,
                suspended,
            )

        except (AzureError, AttributeError, KeyError, TypeError, ValueError) as exc:
            raise AdmissionUnavailable("Cannot read a valid usage state") from exc

    def reserve(
        self, request_id: str, *, reservation_micros: int, monthly_limit_micros: int
    ) -> None:
        """Atomically reserve quota for a single request.

        Reads the shared ``state`` row, evaluates the admission policy at the
        current clock time, and commits both the ``reservation-<request_id>``
        row and the updated ``state`` row in one entity-group transaction.

        The shared ``state`` row also carries the ``suspended`` flag. It is
        introduced and validated as part of the state read: it must be a
        boolean, otherwise the state is considered invalid and the request
        fails closed with :class:`AdmissionUnavailable`. When the validated
        flag is ``True``, admission is refused with :class:`AdmissionSuspended`
        before any quota is evaluated or reserved.

        Retries up to ``MAX_ATTEMPTS`` times only on a confirmed optimistic
        concurrency conflict (HTTP 412 on the second transaction operation).

        Args:
            request_id: Unique identifier for the request, used to build the
                idempotency row key ``reservation-<request_id>``.
            reservation_micros: Positive micro-unit amount to reserve against
                the monthly allowance.
            monthly_limit_micros: Non-negative monthly allowance ceiling in
                micro-units.

        Raises:
            AdmissionSuspended: If the shared state row is flagged as
                suspended, so no paid request is admitted.
            AdmissionDenied: Propagated from ``reserve_usage`` when a minute,
                daily, or monthly quota limit is exceeded.
            AdmissionUnavailable: If the stored state is missing/invalid
                (including a non-boolean ``suspended`` flag), the request ID
                already exists, an Azure or confirmation error occurs, or
                ETag conflicts persist after all retry attempts.
        """
        for attempt in range(MAX_ATTEMPTS):
            usage_state, etag, suspended = self._read_state()

            if suspended:
                raise AdmissionSuspended("Paid requests are suspended")

            # Re-evaluate the policy with a fresh clock reading on every attempt
            # so retries reflect both the latest state and the current time.
            new_state = reserve_usage(
                usage_state,
                now=self.clock(),
                reservation_micros=reservation_micros,
                monthly_limit_micros=monthly_limit_micros,
            )
            assert new_state.last_admitted_at is not None
            admitted_at_iso = new_state.last_admitted_at.isoformat()

            # Both operations share the same PartitionKey so Azure Table Storage
            # executes them as a single atomic batch:
            #   index 0: create the per-request reservation (blocks duplicates)
            #   index 1: merge the updated state only if its ETag still matches
            operations = [
                (
                    "create",
                    {
                        "PartitionKey": self.partition_key,
                        "RowKey": f"reservation-{request_id}",
                        "reserved_micros": reservation_micros,
                        "reserved_at": admitted_at_iso,
                    },
                ),
                (
                    "update",
                    {
                        "PartitionKey": self.partition_key,
                        "RowKey": "state",
                        "last_admitted_at": admitted_at_iso,
                        "minute_requests": new_state.minute_requests,
                        "day_requests": new_state.day_requests,
                        "monthly_committed_micros": new_state.monthly_committed_micros,
                    },
                    {
                        "mode": UpdateMode.MERGE,
                        "etag": etag,
                        "match_condition": MatchConditions.IfNotModified,
                    },
                ),
            ]

            try:
                self.table.submit_transaction(operations)
                return
            except TableTransactionError as exc:
                # Only retry when Azure confirms the state update (index 1)
                # failed with HTTP 412 (ETag mismatch), meaning the whole batch
                # rolled back cleanly and another writer updated the state.
                is_state_conflict = (
                    getattr(exc, "status_code", None) == 412
                    and getattr(exc, "index", None) == 1
                )
                if is_state_conflict and attempt < MAX_ATTEMPTS - 1:
                    continue
                if is_state_conflict:
                    raise AdmissionUnavailable(
                        "Usage state version conflict persisted after retries"
                    ) from exc
                # Non-conflict transaction failures (e.g., HTTP 409 on index 0
                # for a replayed request_id) must fail closed without retrying.
                raise AdmissionUnavailable(
                    "Cannot commit usage reservation transaction"
                ) from exc
            except AzureError as exc:
                # Transport errors or lost acknowledgements leave the write
                # outcome uncertain: fail closed and preserve any committed
                # reservation instead of retrying or rolling it back.
                raise AdmissionUnavailable(
                    "Cannot confirm usage reservation transaction"
                ) from exc

    def reconcile(self, request_id: str, *, actual_micros: int | None) -> None:
        """Record confirmed cost and release any unused current-month allowance.

        Reads the ``reservation-<request_id>`` row together with the shared
        ``state`` row and, when the reservation was made in the current month,
        releases the unused portion of the reservation from the monthly
        allowance. The reservation update and the allowance release are
        committed in a single entity-group transaction so the confirmed cost
        and the released allowance can never diverge.

        Reconciliation is idempotent: re-running it with the same
        ``actual_micros`` succeeds without further changes, while a different
        amount fails closed.

        Args:
            request_id: Unique identifier of the request whose reservation
                should be reconciled.
            actual_micros: Confirmed cost in micro-units. ``None`` means the
                cost is unknown, so the reservation is left untouched.

        Raises:
            AdmissionUnavailable: If the reservation or usage state cannot be
                read or is invalid, the confirmed cost exceeds the reservation,
                the reservation was already reconciled with a different
                amount, a transaction or confirmation error occurs, or ETag
                conflicts persist after all retry attempts.
        """

        # Nothing to reconcile when the cost is unknown: the full reservation
        # stays committed and the idempotency row is left as-is.
        if actual_micros is None:
            return

        validate_int_notboolean_notnegative(
            actual_micros,
            "actual_micros must be a non-negative integer",
        )

        reservation_key = f"reservation-{request_id}"
        for _ in range(MAX_ATTEMPTS):
            # Previously admitted requests must settle even while admission is suspended.
            usage_state, state_etag, _ = self._read_state()

            try:
                entity = self.table.get_entity(
                    partition_key=self.partition_key,
                    row_key=reservation_key,
                )

                reserved_micros = entity["reserved_micros"]
                validate_int_notboolean_positive(
                    reserved_micros,
                    "reserved_micros must be a positive integer",
                )

                # The reservation timestamp must be timezone-aware so it can be
                # compared reliably against the usage state timestamp.
                reserved_at = datetime.fromisoformat(entity["reserved_at"])
                if reserved_at.utcoffset() is None:
                    raise ValueError("Reservation timestamp must include a timezone")
                reserved_at = to_utc(reserved_at)

                # Reject missing, blank, or wildcard ("*") ETags so the
                # conditional update cannot bypass optimistic concurrency.
                reservation_etag = entity.metadata["etag"]
                if not isinstance(
                    reservation_etag, str
                ) or reservation_etag.strip() in {"", "*"}:
                    raise ValueError("Invalid reservation ETag")

                stored_actual_micros = entity.get("actual_micros")
                if "actual_micros" in entity:
                    validate_int_notboolean_notnegative(
                        stored_actual_micros,
                        "Stored cost must be a non-negative integer",
                    )
                    if stored_actual_micros > reserved_micros:
                        raise ValueError("Stored cost exceeds the reservation")

            except (AzureError, AttributeError, KeyError, TypeError, ValueError) as exc:
                raise AdmissionUnavailable("Cannot read a valid reservation") from exc

            # The reservation was already reconciled: succeed only when the
            # confirmed amount matches, otherwise fail closed.
            if stored_actual_micros is not None:
                if stored_actual_micros == actual_micros:
                    return
                raise AdmissionUnavailable(
                    "Reservation already reconciled with a different amount"
                )

            if actual_micros > reserved_micros:
                raise AdmissionUnavailable("Confirmed cost exceeds the reservation")

            # Operation 0 persists the confirmed cost on the reservation row;
            # the optional operation 1 releases the unused allowance from the
            # shared state row.
            operations = [
                (
                    "update",
                    {
                        "PartitionKey": self.partition_key,
                        "RowKey": reservation_key,
                        "actual_micros": actual_micros,
                    },
                    {
                        "mode": UpdateMode.MERGE,
                        "etag": reservation_etag,
                        "match_condition": MatchConditions.IfNotModified,
                    },
                ),
            ]

            last_admitted_at = usage_state.last_admitted_at
            if last_admitted_at is None or last_admitted_at < reserved_at:
                raise AdmissionUnavailable("Usage state predates the reservation")

            # Only reservations belonging to the month currently tracked by the
            # usage state may release allowance; earlier months have already
            # been rolled over and must not affect the current counters.
            state_date = to_utc(last_admitted_at)
            state_month = (state_date.year, state_date.month)
            reservation_month = (reserved_at.year, reserved_at.month)
            if state_month == reservation_month:
                committed_micros = usage_state.monthly_committed_micros
                if committed_micros < reserved_micros:
                    raise AdmissionUnavailable(
                        "Usage state does not cover the reservation"
                    )

                # Release the difference between the reserved and the confirmed
                # amount back to the current monthly allowance.
                unused_micros = reserved_micros - actual_micros
                new_committed_micros = committed_micros - unused_micros
                operations.append(
                    (
                        "update",
                        {
                            "PartitionKey": self.partition_key,
                            "RowKey": "state",
                            "monthly_committed_micros": new_committed_micros,
                        },
                        {
                            "mode": UpdateMode.MERGE,
                            "etag": state_etag,
                            "match_condition": MatchConditions.IfNotModified,
                        },
                    )
                )

            try:
                # Both operations share the same PartitionKey so Azure Table
                # Storage executes them as a single atomic batch.
                self.table.submit_transaction(operations)
                return
            except TableTransactionError as exc:
                # A 412 (ETag mismatch) means the batch rolled back cleanly and
                # another writer updated the state: retry with fresh ETags.
                if exc.status_code == 412 and exc.index in range(len(operations)):
                    continue
                raise AdmissionUnavailable("Cannot commit reconciliation") from exc
            except AzureError as exc:
                # Transport errors or lost acknowledgements leave the outcome
                # uncertain: fail closed without retrying or rolling back.
                raise AdmissionUnavailable("Cannot confirm reconciliation") from exc

        raise AdmissionUnavailable(
            "Reconciliation version conflict persisted after retries"
        )

    def check_readiness(self) -> None:
        """Verify that the shared quota state exists and can be read."""
        self._read_state()
