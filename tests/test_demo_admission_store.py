"""Test atomic reservations and reconciliation against a fake Table service."""

from datetime import UTC, datetime

import pytest
from azure.core import MatchConditions
from azure.core.exceptions import ResourceNotFoundError, ServiceResponseError
from azure.data.tables import TableTransactionError, UpdateMode

from backend.app import admission, admission_store

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)
PARTITION = "demo"


def transaction_error(status_code, index):
    error = TableTransactionError(message="Synthetic Table response", index=index)
    error.status_code = status_code
    return error


class Entity(dict):
    def __init__(self, properties, etag):
        super().__init__(properties)
        self.metadata = {"etag": etag}


class FakeTable:
    def __init__(self):
        self.state = {
            "PartitionKey": PARTITION,
            "RowKey": "state",
            "suspended": False,
            "last_admitted_at": "",
            "minute_requests": 0,
            "day_requests": 0,
            "monthly_committed_micros": 0,
        }
        self.reservations = {}
        self.reservation_etags = {}
        self.etag = "version-0"
        self.after_next_read = {}
        self.always_conflicts = False
        self.lose_acknowledgement = False
        self.submissions = 0

    def get_entity(self, partition_key, row_key, **_kwargs):
        assert partition_key == PARTITION
        if row_key == "state":
            if self.state is None:
                raise ResourceNotFoundError("Usage state is missing")
            snapshot = Entity(self.state, self.etag)
        else:
            if row_key not in self.reservations:
                raise ResourceNotFoundError("Reservation is missing")
            snapshot = Entity(
                self.reservations[row_key], self.reservation_etags[row_key]
            )

        compete = self.after_next_read.pop(row_key, None)
        if compete is not None:
            compete()
        return snapshot

    def submit_transaction(self, operations, **_kwargs):
        self.submissions += 1
        operations = list(operations)
        row_keys = [entity["RowKey"] for _, entity, *_ in operations]
        assert 1 <= len(row_keys) <= 2
        assert len(set(row_keys)) == len(row_keys)

        for index, (operation, entity, *options) in enumerate(operations):
            assert entity["PartitionKey"] == PARTITION
            row_key = entity["RowKey"]
            if operation == "create":
                assert index == 0 and row_key != "state"
                if row_key in self.reservations:
                    raise transaction_error(409, index)
                continue

            assert operation == "update"
            (condition,) = options
            assert condition["mode"] == UpdateMode.MERGE
            assert condition["match_condition"] == MatchConditions.IfNotModified
            etag = self.etag if row_key == "state" else self.reservation_etags[row_key]
            if self.always_conflicts or condition["etag"] != etag:
                raise transaction_error(412, index)

        for operation, entity, *_ in operations:
            row_key = entity["RowKey"]
            etag = f"version-{self.submissions}"
            if row_key == "state":
                self.state.update(entity)
                self.etag = etag
            else:
                if operation == "create":
                    self.reservations[row_key] = dict(entity)
                else:
                    self.reservations[row_key].update(entity)
                self.reservation_etags[row_key] = etag

        if self.lose_acknowledgement:
            raise ServiceResponseError("Synthetic lost acknowledgement")
        return [{} for _ in operations]


def store_for(table, *, now=NOW):
    return admission_store.TableAdmissionStore(
        table, partition_key=PARTITION, clock=lambda: now
    )


def reserve(store, request_id, amount=60):
    return store.reserve(
        request_id, reservation_micros=amount, monthly_limit_micros=100
    )


def test_commits_the_global_state_and_reservation_in_one_transaction():
    table = FakeTable()

    reserve(store_for(table), "request-1")

    assert table.submissions == 1
    assert datetime.fromisoformat(table.state["last_admitted_at"]) == NOW
    assert table.state["minute_requests"] == table.state["day_requests"] == 1
    assert table.state["monthly_committed_micros"] == 60
    reservation = table.reservations["reservation-request-1"]
    assert reservation["reserved_micros"] == 60
    assert datetime.fromisoformat(reservation["reserved_at"]) == NOW


@pytest.mark.parametrize("amount", [40, 60])
def test_concurrent_writer_forces_a_fresh_quota_decision(amount):
    table = FakeTable()
    first = store_for(table)
    second = store_for(table)
    table.after_next_read["state"] = lambda: reserve(second, "winner", amount=60)

    if amount == 40:
        reserve(first, "contender", amount=amount)
        assert table.submissions == 3
        assert table.state["day_requests"] == 2
        assert table.state["monthly_committed_micros"] == 100
        assert set(table.reservations) == {
            "reservation-winner",
            "reservation-contender",
        }
    else:
        with pytest.raises(admission.AdmissionDenied) as denial:
            reserve(first, "contender", amount=amount)
        assert denial.value.reason == "monthly_allowance"
        assert table.submissions == 2
        assert table.state["day_requests"] == 1
        assert table.state["monthly_committed_micros"] == 60
        assert set(table.reservations) == {"reservation-winner"}


def test_replaying_a_request_id_cannot_reserve_twice():
    table = FakeTable()
    reserve(store_for(table), "same-request", amount=40)

    with pytest.raises(admission_store.AdmissionUnavailable):
        reserve(store_for(table), "same-request", amount=40)

    assert table.submissions == 2
    assert table.state["day_requests"] == 1
    assert table.state["monthly_committed_micros"] == 40
    assert set(table.reservations) == {"reservation-same-request"}


@pytest.mark.parametrize(
    "failure",
    [
        "missing_row",
        "missing_counter",
        "missing_etag",
        "wildcard_etag",
        "empty_timestamp_with_usage",
        "naive_timestamp",
    ],
)
def test_invalid_storage_state_fails_closed(failure):
    table = FakeTable()
    if failure == "missing_row":
        table.state = None
    elif failure == "missing_counter":
        del table.state["monthly_committed_micros"]
    elif failure == "missing_etag":
        table.etag = None
    elif failure == "wildcard_etag":
        table.etag = "*"
    elif failure == "empty_timestamp_with_usage":
        table.state["monthly_committed_micros"] = 10
    else:
        table.state["last_admitted_at"] = "2026-12-06T12:00:00"

    with pytest.raises(admission_store.AdmissionUnavailable):
        reserve(store_for(table), "request-1")

    assert table.submissions == 0
    assert not table.reservations


def test_lost_acknowledgement_denies_permission_and_preserves_the_reservation():
    table = FakeTable()
    table.lose_acknowledgement = True

    with pytest.raises(admission_store.AdmissionUnavailable):
        reserve(store_for(table), "request-1")

    assert table.submissions == 1
    assert table.state["monthly_committed_micros"] == 60
    assert set(table.reservations) == {"reservation-request-1"}


def test_persistent_etag_conflicts_stop_after_three_attempts():
    table = FakeTable()
    table.always_conflicts = True

    with pytest.raises(admission_store.AdmissionUnavailable):
        reserve(store_for(table), "request-1")

    assert table.submissions == 3
    assert table.state["monthly_committed_micros"] == 0
    assert not table.reservations


@pytest.fixture
def pending_reservation():
    table = FakeTable()
    store = store_for(table)
    reserve(store, "request-1", amount=60)
    return table, store


@pytest.mark.parametrize("actual_micros", [0, 25, 60])
def test_confirmed_cost_replaces_reservation_without_refunding_request_counts(
    pending_reservation, actual_micros
):
    table, store = pending_reservation

    store.reconcile("request-1", actual_micros=actual_micros)

    assert table.submissions == 2
    assert table.state["monthly_committed_micros"] == actual_micros
    assert table.state["minute_requests"] == table.state["day_requests"] == 1
    assert datetime.fromisoformat(table.state["last_admitted_at"]) == NOW
    assert table.reservations["reservation-request-1"]["actual_micros"] == actual_micros
    assert table.reservations["reservation-request-1"]["reserved_micros"] == 60


def test_uncertain_cost_leaves_the_full_reservation_in_place(pending_reservation):
    table, store = pending_reservation

    store.reconcile("request-1", actual_micros=None)

    assert table.submissions == 1
    assert table.state["monthly_committed_micros"] == 60
    assert "actual_micros" not in table.reservations["reservation-request-1"]


def test_replayed_settlement_can_only_confirm_the_same_amount(pending_reservation):
    table, store = pending_reservation
    store.reconcile("request-1", actual_micros=25)
    restarted = store_for(table)

    restarted.reconcile("request-1", actual_micros=25)
    with pytest.raises(admission_store.AdmissionUnavailable):
        restarted.reconcile("request-1", actual_micros=20)

    assert table.submissions == 2
    assert table.state["monthly_committed_micros"] == 25
    assert table.reservations["reservation-request-1"]["actual_micros"] == 25


def test_late_settlement_does_not_release_the_next_months_allowance(
    pending_reservation,
):
    table, _ = pending_reservation
    next_month = store_for(table, now=datetime(2027, 1, 1, tzinfo=UTC))
    reserve(next_month, "january-request", amount=50)
    january_etag = table.etag

    next_month.reconcile("request-1", actual_micros=25)

    assert table.submissions == 3
    assert table.etag == january_etag
    assert table.state["monthly_committed_micros"] == 50
    assert table.reservations["reservation-request-1"]["actual_micros"] == 25


def test_state_conflict_retries_without_overwriting_new_reservations(
    pending_reservation,
):
    table, store = pending_reservation
    table.after_next_read["state"] = lambda: reserve(store_for(table), "new", amount=40)

    store.reconcile("request-1", actual_micros=25)

    assert table.submissions == 4
    assert table.state["day_requests"] == 2
    assert table.state["monthly_committed_micros"] == 65
    assert table.reservations["reservation-new"]["reserved_micros"] == 40


def test_concurrent_settlement_releases_the_difference_once(pending_reservation):
    table, store = pending_reservation
    other_store = store_for(table)
    table.after_next_read["reservation-request-1"] = lambda: other_store.reconcile(
        "request-1", actual_micros=25
    )

    store.reconcile("request-1", actual_micros=25)

    assert table.state["monthly_committed_micros"] == 25
    assert table.reservations["reservation-request-1"]["actual_micros"] == 25


def test_retry_after_lost_settlement_acknowledgement_is_safe(pending_reservation):
    table, store = pending_reservation
    table.lose_acknowledgement = True

    with pytest.raises(admission_store.AdmissionUnavailable):
        store.reconcile("request-1", actual_micros=25)
    assert table.state["monthly_committed_micros"] == 25

    table.lose_acknowledgement = False
    store.reconcile("request-1", actual_micros=25)
    assert table.submissions == 2
    assert table.state["monthly_committed_micros"] == 25


def test_cost_above_the_reservation_is_a_controlled_failure(pending_reservation):
    table, store = pending_reservation

    with pytest.raises(admission_store.AdmissionUnavailable):
        store.reconcile("request-1", actual_micros=61)

    assert table.submissions == 1
    assert table.state["monthly_committed_micros"] == 60
    assert "actual_micros" not in table.reservations["reservation-request-1"]


@pytest.mark.parametrize("actual_micros", [-1, False, 25.0])
def test_invalid_confirmed_cost_is_rejected(pending_reservation, actual_micros):
    table, store = pending_reservation

    with pytest.raises(ValueError):
        store.reconcile("request-1", actual_micros=actual_micros)

    assert table.submissions == 1
    assert table.state["monthly_committed_micros"] == 60


def test_inconsistent_monthly_state_never_releases_allowance(pending_reservation):
    table, store = pending_reservation
    table.state["monthly_committed_micros"] = 50

    with pytest.raises(admission_store.AdmissionUnavailable):
        store.reconcile("request-1", actual_micros=25)

    assert table.submissions == 1
    assert table.state["monthly_committed_micros"] == 50
    assert "actual_micros" not in table.reservations["reservation-request-1"]


@pytest.mark.parametrize("value", [None, 0, 1, "false", "true"])
def test_suspension_requires_a_boolean_on_every_reservation(value):
    table = FakeTable()
    store = store_for(table)
    store.check_readiness()
    table.state["suspended"] = value
    with pytest.raises(admission_store.AdmissionUnavailable):
        reserve(store, "invalid")
    assert table.submissions == 0
    assert not table.reservations


def test_suspension_wins_a_race_with_an_uncommitted_reservation():
    table = FakeTable()

    def pause():
        table.state["suspended"] = True
        table.etag = "operator-pause"

    table.after_next_read["state"] = pause
    with pytest.raises(admission_store.AdmissionUnavailable):
        reserve(store_for(table), "contender")
    assert table.submissions == 1
    assert table.state["suspended"] is True
    assert table.state["last_admitted_at"] == ""
    assert table.state["minute_requests"] == table.state["day_requests"] == 0
    assert table.state["monthly_committed_micros"] == 0
    assert not table.reservations


def test_suspension_preserves_settlement_and_remaining_quota(pending_reservation):
    table, store = pending_reservation
    table.state["suspended"] = True
    table.etag = "operator-pause"
    store.check_readiness()
    before = table.state.copy()
    with pytest.raises(admission_store.AdmissionUnavailable):
        reserve(store, "blocked", amount=10)
    assert table.state == before
    assert table.submissions == 1
    store.reconcile("request-1", actual_micros=25)
    assert table.state == {**before, "monthly_committed_micros": 25}
    assert table.reservations["reservation-request-1"]["actual_micros"] == 25
    table.state["suspended"] = False
    table.etag = "operator-resume"
    reserve(store, "resumed", amount=10)
    assert table.state["day_requests"] == 2
    assert table.state["monthly_committed_micros"] == 35
    assert set(table.reservations) == {"reservation-request-1", "reservation-resumed"}
