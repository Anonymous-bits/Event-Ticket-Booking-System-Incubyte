"""Pure business rules for bookings.

Kept free of I/O so they are trivial to unit test and reuse. Each guard raises a
domain error with a user friendly message when a rule is broken.
"""

from datetime import datetime
from decimal import Decimal

from app.core.errors import BusinessRuleError, ConflictError, PermissionDeniedError
from app.domain.models import Booking, Event


def calculate_total(unit_price: Decimal, tickets: int) -> Decimal:
    """Total price = ticket price at the time of booking x number of tickets."""
    return unit_price * tickets


def ensure_can_book(event: Event, tickets: int, now: datetime) -> None:
    if tickets < 1:
        raise BusinessRuleError("Number of tickets must be at least 1")
    if event.has_started(now):
        raise BusinessRuleError("Cannot book tickets for an event that has already started")
    if event.is_sold_out:
        raise BusinessRuleError("Event is sold out")
    if tickets > event.seats_available:
        raise BusinessRuleError(f"Only {event.seats_available} seats available")


def ensure_can_cancel(booking: Booking, user_id: str, event_starts_at: datetime, now: datetime) -> None:
    if booking.user_id != user_id:
        raise PermissionDeniedError("You can only cancel your own bookings")
    if booking.is_cancelled:
        raise ConflictError("Booking is already cancelled")
    if now >= event_starts_at:
        raise BusinessRuleError("Bookings cannot be cancelled after the event has started")


def can_cancel(booking: Booking, event_starts_at: datetime, now: datetime) -> bool:
    """Non-raising variant used to tell clients whether a Cancel action is available."""
    return not booking.is_cancelled and now < event_starts_at
