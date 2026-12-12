"""Request and response bodies for booking related endpoints."""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field, StrictInt

from app.domain.booking_rules import can_cancel
from app.domain.models import Booking, BookingStatus
from app.schemas.events import MoneyOut


class BookTicketsRequest(BaseModel):
    tickets: Annotated[StrictInt, Field(ge=1, description="Whole number of tickets, at least 1")]


class AddSeatsRequest(BaseModel):
    seats: Annotated[StrictInt, Field(ge=1, description="Whole number of seats to add, at least 1")]


class BookingResponse(BaseModel):
    id: str
    user_id: str
    event_id: str
    event_code: str
    event_name: str
    venue: str
    event_date_time: datetime
    tickets: int
    unit_price: MoneyOut
    total_price: MoneyOut
    status: BookingStatus
    booked_at: datetime
    cancelled_at: datetime | None
    can_cancel: bool

    @classmethod
    def from_entity(cls, booking: Booking, now: datetime) -> "BookingResponse":
        return cls(
            id=booking.id,
            user_id=booking.user_id,
            event_id=booking.event_id,
            event_code=booking.event_code,
            event_name=booking.event_name,
            venue=booking.venue,
            event_date_time=booking.event_date_time,
            tickets=booking.tickets,
            unit_price=booking.unit_price,
            total_price=booking.total_price,
            status=booking.status,
            booked_at=booking.booked_at,
            cancelled_at=booking.cancelled_at,
            can_cancel=can_cancel(booking, booking.event_date_time, now),
        )
