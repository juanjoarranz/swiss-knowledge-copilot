"""Exercise fixed UTC quota windows and the monthly reservation decision."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from backend.app import admission

NOW = datetime(2026, 12, 5, 12, 0, tzinfo=UTC)


def reserve(state, now, reservation_micros=10, monthly_limit_micros=1_000):
    return admission.reserve_usage(
        state,
        now=now,
        reservation_micros=reservation_micros,
        monthly_limit_micros=monthly_limit_micros,
    )


def test_reservation_returns_a_new_state_and_normalizes_to_utc():
    empty = admission.UsageState()
    local_time = NOW.astimezone(timezone(timedelta(hours=1)))

    reserved = reserve(empty, local_time)

    assert empty == admission.UsageState()
    assert reserved == admission.UsageState(
        last_admitted_at=NOW,
        minute_requests=1,
        day_requests=1,
        monthly_committed_micros=10,
    )
    assert reserved.last_admitted_at.tzinfo is UTC


def test_fourth_request_is_denied_until_the_next_utc_minute():
    state = admission.UsageState()
    for offset in (0, 20, 40):
        state = reserve(state, NOW + timedelta(seconds=offset))

    with pytest.raises(admission.AdmissionDenied) as denial:
        reserve(state, NOW + timedelta(seconds=59))

    assert denial.value.reason == "minute_limit"
    assert state.minute_requests == state.day_requests == 3
    assert state.monthly_committed_micros == 30

    advanced = reserve(state, NOW + timedelta(minutes=1))
    assert advanced.minute_requests == 1
    assert advanced.day_requests == 4
    assert advanced.monthly_committed_micros == 40


def test_twenty_sixth_request_is_denied_until_utc_midnight():
    state = admission.UsageState()
    first = NOW.replace(hour=23, minute=35)
    for offset in range(25):
        state = reserve(state, first + timedelta(minutes=offset))

    with pytest.raises(admission.AdmissionDenied) as denial:
        reserve(state, first + timedelta(minutes=24, seconds=59))

    assert denial.value.reason == "daily_limit"
    assert state.day_requests == 25
    assert state.monthly_committed_micros == 250

    advanced = reserve(state, first + timedelta(minutes=25))
    assert advanced.minute_requests == advanced.day_requests == 1
    assert advanced.monthly_committed_micros == 260


def test_allowance_accepts_exact_balance_and_resets_at_the_next_utc_month():
    end_of_month = datetime(2026, 12, 31, 23, 59, tzinfo=UTC)
    first = reserve(admission.UsageState(), end_of_month, 80, 100)
    full = reserve(first, end_of_month + timedelta(seconds=1), 20, 100)
    assert full.monthly_committed_micros == 100

    with pytest.raises(admission.AdmissionDenied) as denial:
        reserve(full, end_of_month + timedelta(seconds=59), 1, 100)

    assert denial.value.reason == "monthly_allowance"
    assert full.minute_requests == full.day_requests == 2
    assert full.monthly_committed_micros == 100

    advanced = reserve(full, end_of_month + timedelta(minutes=1), 100, 100)
    assert advanced.minute_requests == advanced.day_requests == 1
    assert advanced.monthly_committed_micros == 100


def test_zero_monthly_allowance_blocks_a_positive_reservation():
    with pytest.raises(admission.AdmissionDenied) as denial:
        reserve(admission.UsageState(), NOW, 1, 0)

    assert denial.value.reason == "monthly_allowance"


@pytest.mark.parametrize(
    ("reservation_micros", "monthly_limit_micros"),
    [(0, 100), (-1, 100), (True, 100), (1.5, 100), (10, -1), (10, True), (10, 1.5)],
)
def test_invalid_money_values_are_rejected(reservation_micros, monthly_limit_micros):
    with pytest.raises(ValueError):
        reserve(admission.UsageState(), NOW, reservation_micros, monthly_limit_micros)


def test_naive_datetime_is_rejected():
    with pytest.raises(ValueError):
        reserve(admission.UsageState(), NOW.replace(tzinfo=None))


def test_clock_moving_backwards_cannot_reset_quota_windows():
    state = reserve(admission.UsageState(), NOW)

    with pytest.raises(ValueError):
        reserve(state, NOW - timedelta(minutes=1))
