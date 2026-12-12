"""Use cases for booking tickets."""

from app.core.clock import Clock
from app.core.errors import BusinessRuleError, NotFoundError
from app.domain.booking_rules import calculate_total, ensure_can_book
from app.domain.models import Booking, BookingStatus, NewBooking, User
from app.domain.ports import BookingRepository, EventRepository
from app.services.event_service import EVENT_NOT_FOUND


class BookingService:
    def __init__(self, events: EventRepository, bookings: BookingRepository, clock: Clock) -> None:
        self._events = events
        self._bookings = bookings
        self._clock = clock

    async def book(self, user: User, event_id: str, tickets: int) -> Booking:
        now = self._clock.now()
        event = await self._events.get(event_id)
        if event is None:
            raise NotFoundError(EVENT_NOT_FOUND)
        ensure_can_book(event, tickets, now)  # fast, friendly validation

        reserved = await self._events.reserve_seats(event_id, tickets, now)
        if reserved is None:
            # Someone else took the seats between our read and the atomic update.
            await self._raise_reservation_failure(event_id, tickets, now)

        booking = NewBooking(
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
            return await self._bookings.add(booking)
        except Exception:
            # Compensate so seats are not lost if the booking cannot be stored.
            await self._events.add_seats(event_id, tickets)
            raise

    async def _raise_reservation_failure(self, event_id: str, tickets: int, now) -> None:
        latest = await self._events.get(event_id)
        if latest is None:
            raise NotFoundError(EVENT_NOT_FOUND)
        ensure_can_book(latest, tickets, now)
        raise BusinessRuleError("Not enough seats available")
