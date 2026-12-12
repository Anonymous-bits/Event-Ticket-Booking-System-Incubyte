"""Use cases for booking tickets, listing and cancelling bookings."""

from dataclasses import dataclass
from datetime import datetime

from app.core.clock import Clock
from app.core.errors import BusinessRuleError, ConflictError, NotFoundError
from app.domain.booking_rules import calculate_total, can_cancel, ensure_can_book, ensure_can_cancel
from app.domain.models import Booking, BookingStatus, NewBooking, User
from app.domain.ports import BookingRepository, EventRepository
from app.services.event_service import EVENT_NOT_FOUND

BOOKING_NOT_FOUND = "Booking not found"


@dataclass(frozen=True)
class BookingView:
    """A booking together with information derived from the live event."""

    booking: Booking
    event_starts_at: datetime
    can_cancel: bool


class BookingService:
    def __init__(self, events: EventRepository, bookings: BookingRepository, clock: Clock) -> None:
        self._events = events
        self._bookings = bookings
        self._clock = clock

    async def book(self, user: User, event_id: str, tickets: int) -> BookingView:
        now = self._clock.now()
        event = await self._events.get(event_id)
        if event is None:
            raise NotFoundError(EVENT_NOT_FOUND)
        ensure_can_book(event, tickets, now)  # fast, friendly validation

        reserved = await self._events.reserve_seats(event_id, tickets, now)
        if reserved is None:
            # Someone else took the seats between our read and the atomic update.
            await self._raise_reservation_failure(event_id, tickets, now)

        new_booking = NewBooking(
            user_id=user.id,
            event_id=reserved.id,
            event_code=reserved.code,
            event_name=reserved.name,
            venue=reserved.venue,
            event_date_time=reserved.date_time,
            tickets=tickets,
            unit_price=reserved.ticket_price,
            total_price=calculate_total(reserved.ticket_price, tickets),
            status=BookingStatus.CONFIRMED,
            booked_at=now,
        )
        try:
            booking = await self._bookings.add(new_booking)
        except Exception:
            # Compensate so seats are not lost if the booking cannot be stored.
            await self._events.add_seats(event_id, tickets)
            raise
        return self._view(booking, reserved.date_time, now)

    async def list_for_user(self, user: User) -> list[BookingView]:
        now = self._clock.now()
        bookings = await self._bookings.list_for_user(user.id)
        events = await self._events.get_many(sorted({b.event_id for b in bookings}))
        views = []
        for booking in bookings:
            event = events.get(booking.event_id)
            starts_at = event.date_time if event else booking.event_date_time
            views.append(self._view(booking, starts_at, now))
        return views

    async def cancel(self, user: User, booking_id: str) -> BookingView:
        now = self._clock.now()
        booking = await self._bookings.get(booking_id)
        if booking is None:
            raise NotFoundError(BOOKING_NOT_FOUND)
        event = await self._events.get(booking.event_id)
        # Use the live event time (it may have been rescheduled); fall back to the
        # snapshot if the event has been deleted.
        starts_at = event.date_time if event else booking.event_date_time
        ensure_can_cancel(booking, user.id, starts_at, now)

        cancelled = await self._bookings.mark_cancelled(booking.id, now)
        if cancelled is None:  # a concurrent request cancelled it first
            raise ConflictError("Booking is already cancelled")
        if event is not None:
            await self._events.add_seats(event.id, cancelled.tickets)
        return self._view(cancelled, starts_at, now)

    async def _raise_reservation_failure(self, event_id: str, tickets: int, now: datetime) -> None:
        latest = await self._events.get(event_id)
        if latest is None:
            raise NotFoundError(EVENT_NOT_FOUND)
        ensure_can_book(latest, tickets, now)
        raise BusinessRuleError("Not enough seats available")

    @staticmethod
    def _view(booking: Booking, starts_at: datetime, now: datetime) -> BookingView:
        return BookingView(booking, starts_at, can_cancel(booking, starts_at, now))
