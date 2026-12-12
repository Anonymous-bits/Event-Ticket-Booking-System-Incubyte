"""BookingService edge cases that are hard to trigger through HTTP (races, failures).

Uses small in-memory fakes of the repository ports, which also demonstrates that the
service depends only on abstractions, not on MongoDB.
"""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from app.core.errors import BusinessRuleError, ConflictError, NotFoundError
from app.domain.models import Booking, BookingStatus, Event, EventCategory, NewBooking, Role, User
from app.services.booking_service import BookingService

NOW = datetime(2030, 6, 1, 12, 0, tzinfo=UTC)
USER = User(id="u1", name="Alice", email="a@example.com", password_hash="x", role=Role.USER, created_at=NOW)


class FixedClock:
    def now(self) -> datetime:
        return NOW


class FakeEvents:
    def __init__(self, *events: Event) -> None:
        self.events = {e.id: e for e in events}
        self.steal_seats_before_reserve = False
        self.delete_before_reserve = False

    async def get(self, event_id):
        return self.events.get(event_id)

    async def get_many(self, event_ids):
        return {i: self.events[i] for i in event_ids if i in self.events}

    async def reserve_seats(self, event_id, seats, now):
        # Simulate another request winning the race between our read and the update.
        if self.steal_seats_before_reserve:
            self.events[event_id] = replace(self.events[event_id], seats_available=0)
        if self.delete_before_reserve:
            self.events.pop(event_id)
        event = self.events.get(event_id)
        if event is None or event.seats_available < seats or event.date_time <= now:
            return None
        self.events[event_id] = replace(event, seats_available=event.seats_available - seats)
        return self.events[event_id]

    async def add_seats(self, event_id, seats):
        event = self.events.get(event_id)
        if event is None:
            return None
        self.events[event_id] = replace(event, seats_available=event.seats_available + seats)
        return self.events[event_id]


class FakeBookings:
    def __init__(self) -> None:
        self.items: dict[str, Booking] = {}
        self.fail_on_add = False
        self.cancel_race = False

    async def add(self, booking: NewBooking) -> Booking:
        if self.fail_on_add:
            raise RuntimeError("database unavailable")
        stored = Booking(**vars(booking), id=f"b{len(self.items) + 1}")
        self.items[stored.id] = stored
        return stored

    async def get(self, booking_id):
        return self.items.get(booking_id)

    async def list_for_user(self, user_id):
        return [b for b in self.items.values() if b.user_id == user_id]

    async def mark_cancelled(self, booking_id, at):
        if self.cancel_race:  # another request cancelled it a moment earlier
            return None
        booking = self.items[booking_id]
        self.items[booking_id] = replace(booking, status=BookingStatus.CANCELLED, cancelled_at=at)
        return self.items[booking_id]


def make_event(seats: int = 10) -> Event:
    return Event(
        id="e1",
        code="ROCK-1",
        name="Rock",
        venue="Hall",
        category=EventCategory.CONCERT,
        date_time=NOW + timedelta(days=1),
        ticket_price=Decimal("10.00"),
        seats_available=seats,
    )


@pytest.fixture
def events():
    return FakeEvents(make_event())


@pytest.fixture
def bookings():
    return FakeBookings()


@pytest.fixture
def service(events, bookings):
    return BookingService(events, bookings, FixedClock())


async def test_lost_race_for_the_last_seats_reports_a_clear_error(service, events):
    events.steal_seats_before_reserve = True

    with pytest.raises(BusinessRuleError, match="sold out"):
        await service.book(USER, "e1", 2)


async def test_event_deleted_during_booking_returns_not_found(service, events):
    events.delete_before_reserve = True

    with pytest.raises(NotFoundError):
        await service.book(USER, "e1", 2)


async def test_reservation_rejected_for_unexpected_reason_gives_generic_error(service, events):
    async def always_fail(*_):
        return None

    events.reserve_seats = always_fail

    with pytest.raises(BusinessRuleError, match="Not enough seats available"):
        await service.book(USER, "e1", 2)


async def test_seats_are_given_back_if_the_booking_cannot_be_saved(service, events, bookings):
    bookings.fail_on_add = True

    with pytest.raises(RuntimeError):
        await service.book(USER, "e1", 4)

    assert events.events["e1"].seats_available == 10


async def test_concurrent_double_cancel_returns_seats_only_once(service, events, bookings):
    view = await service.book(USER, "e1", 3)
    bookings.cancel_race = True

    with pytest.raises(ConflictError, match="already cancelled"):
        await service.cancel(USER, view.booking.id)

    assert events.events["e1"].seats_available == 7


async def test_list_uses_the_snapshot_time_when_the_event_was_deleted(service, events):
    await service.book(USER, "e1", 1)
    events.events.clear()

    [view] = await service.list_for_user(USER)

    assert view.event_starts_at == NOW + timedelta(days=1)
    assert view.can_cancel is True
