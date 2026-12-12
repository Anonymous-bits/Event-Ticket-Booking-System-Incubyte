"""Pure business rules for booking and cancelling tickets."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from app.core.errors import BusinessRuleError, ConflictError, PermissionDeniedError
from app.domain.booking_rules import calculate_total, ensure_can_book, ensure_can_cancel
from app.domain.models import Booking, BookingStatus, Event, EventCategory

NOW = datetime(2030, 6, 1, 12, 0, tzinfo=UTC)


def make_event(**overrides) -> Event:
    values = dict(
        id="e1",
        code="ROCK-1",
        name="Rock Night",
        venue="Hall",
        category=EventCategory.CONCERT,
        date_time=NOW + timedelta(days=10),
        ticket_price=Decimal("49.99"),
        seats_available=10,
    )
    values.update(overrides)
    return Event(**values)


def make_booking(**overrides) -> Booking:
    values = dict(
        id="b1",
        user_id="u1",
        event_id="e1",
        event_code="ROCK-1",
        event_name="Rock Night",
        venue="Hall",
        event_date_time=NOW + timedelta(days=10),
        tickets=2,
        unit_price=Decimal("49.99"),
        total_price=Decimal("99.98"),
        status=BookingStatus.CONFIRMED,
        booked_at=NOW - timedelta(days=1),
        cancelled_at=None,
    )
    values.update(overrides)
    return Booking(**values)


class TestCalculateTotal:
    def test_multiplies_ticket_price_by_number_of_tickets_exactly(self):
        assert calculate_total(Decimal("49.99"), 3) == Decimal("149.97")

    def test_free_events_cost_nothing(self):
        assert calculate_total(Decimal("0"), 4) == Decimal("0")


class TestEnsureCanBook:
    def test_accepts_a_valid_request(self):
        ensure_can_book(make_event(seats_available=10), tickets=10, now=NOW)

    @pytest.mark.parametrize("tickets", [0, -1])
    def test_rejects_less_than_one_ticket(self, tickets):
        with pytest.raises(BusinessRuleError, match="at least 1"):
            ensure_can_book(make_event(), tickets=tickets, now=NOW)

    def test_rejects_more_tickets_than_seats_available(self):
        with pytest.raises(BusinessRuleError, match="Only 3 seats available"):
            ensure_can_book(make_event(seats_available=3), tickets=4, now=NOW)

    def test_rejects_a_sold_out_event(self):
        with pytest.raises(BusinessRuleError, match="sold out"):
            ensure_can_book(make_event(seats_available=0), tickets=1, now=NOW)

    def test_rejects_an_event_that_already_started(self):
        with pytest.raises(BusinessRuleError, match="already started"):
            ensure_can_book(make_event(date_time=NOW), tickets=1, now=NOW)


class TestEnsureCanCancel:
    def test_owner_can_cancel_before_the_event(self):
        ensure_can_cancel(make_booking(), user_id="u1", event_starts_at=NOW + timedelta(hours=1), now=NOW)

    def test_other_users_cannot_cancel(self):
        with pytest.raises(PermissionDeniedError):
            ensure_can_cancel(
                make_booking(), user_id="intruder", event_starts_at=NOW + timedelta(days=1), now=NOW
            )

    def test_cannot_cancel_twice(self):
        booking = make_booking(status=BookingStatus.CANCELLED, cancelled_at=NOW)

        with pytest.raises(ConflictError, match="already cancelled"):
            ensure_can_cancel(booking, user_id="u1", event_starts_at=NOW + timedelta(days=1), now=NOW)

    def test_cannot_cancel_once_the_event_started(self):
        with pytest.raises(BusinessRuleError, match="after the event has started"):
            ensure_can_cancel(make_booking(), user_id="u1", event_starts_at=NOW, now=NOW)
