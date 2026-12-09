from dataclasses import dataclass
from datetime import datetime

from knowledge_copilot.utils.conversions import to_utc
from knowledge_copilot.utils.validations import (
    validate_int_notboolean_notnegative,
    validate_int_notboolean_positive,
)

MINUTE_REQUEST_LIMIT = 3
DAY_REQUEST_LIMIT = 25


@dataclass(frozen=True)
class UsageState:
    last_admitted_at: datetime | None = None
    minute_requests: int = 0
    day_requests: int = 0
    monthly_committed_micros: int = 0


class AdmissionDenied(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def reserve_usage(
    state: UsageState,
    *,
    now: datetime,
    reservation_micros: int,
    monthly_limit_micros: int,
) -> UsageState:
    """Reserve usage capacity for a single request against the admission limits.

    The returned :class:`UsageState` reflects the request *after* it has been
    counted, so callers should persist it to keep the minute, daily and
    monthly windows consistent.

    Args:
        state: The current usage state, as previously returned by this function.
        now: The timezone-aware timestamp of the request. Naive datetimes are
            rejected, and ``now`` must not be earlier than
            ``state.last_admitted_at``.
        reservation_micros: The amount of the monthly allowance to commit for
            this request, in micro-units. Must be a positive int.
        monthly_limit_micros: The total monthly allowance, in micro-units. Must
            be a non-negative int.

    Returns:
        UsageState: The updated usage state including the new reservation.

    Raises:
        AdmissionDenied: If the request exceeds the per-minute limit
            (``"minute_limit"``), the daily limit (``"daily_limit"``) or the
            monthly allowance (``"monthly_allowance"``).
        ValueError: If ``now`` is naive or precedes ``state.last_admitted_at``.
    """
    validate_int_notboolean_positive(
        reservation_micros,
        f"reservation_micros must be a positive int, got {reservation_micros!r}.",
    )
    validate_int_notboolean_notnegative(
        monthly_limit_micros,
        f"monthly_limit_micros must be a non-negative int, got {monthly_limit_micros!r}.",
    )

    if now.utcoffset() is None:
        raise ValueError(
            "now must be a timezone-aware datetime (naive datetimes are not supported). "
            "Attach a tzinfo (e.g. datetime.now(timezone.utc)) before calling reserve_usage."
        )
    now_utc = to_utc(now)

    last_utc = (
        to_utc(state.last_admitted_at) if state.last_admitted_at is not None else None
    )

    if last_utc is not None:
        if now_utc < last_utc:
            raise ValueError(
                "now must not be earlier than state.last_admitted_at "
                f"({now_utc.isoformat()} < {last_utc.isoformat()})."
            )
        now_minute = now_utc.replace(second=0, microsecond=0)
        last_minute = last_utc.replace(second=0, microsecond=0)
        same_minute = now_minute == last_minute
        same_day = now_utc.date() == last_utc.date()
        same_month = (now_utc.year, now_utc.month) == (last_utc.year, last_utc.month)

    else:
        same_minute = False
        same_day = False
        same_month = False

    minute_requests = (state.minute_requests if same_minute else 0) + 1
    day_requests = (state.day_requests if same_day else 0) + 1
    previous_monthly_micros = state.monthly_committed_micros if same_month else 0
    monthly_committed_micros = previous_monthly_micros + reservation_micros

    # Validate limits before building the new state
    if minute_requests > MINUTE_REQUEST_LIMIT:
        raise AdmissionDenied("minute_limit")

    if day_requests > DAY_REQUEST_LIMIT:
        raise AdmissionDenied("daily_limit")

    if monthly_committed_micros > monthly_limit_micros:
        raise AdmissionDenied("monthly_allowance")

    newUsageState = UsageState(
        last_admitted_at=now_utc,
        minute_requests=minute_requests,
        day_requests=day_requests,
        monthly_committed_micros=monthly_committed_micros,
    )

    return newUsageState
