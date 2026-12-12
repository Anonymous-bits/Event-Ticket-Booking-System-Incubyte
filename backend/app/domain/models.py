"""Domain entities. Plain dataclasses, free of web and database concerns."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum


class Role(StrEnum):
    USER = "user"
    ADMIN = "admin"


@dataclass(frozen=True)
class User:
    id: str
    name: str
    email: str
    password_hash: str
    role: Role
    created_at: datetime

    @property
    def is_admin(self) -> bool:
        return self.role is Role.ADMIN


class EventCategory(StrEnum):
    CONCERT = "concert"
    CONFERENCE = "conference"
    SPORTS = "sports"
    THEATRE = "theatre"
    COMEDY = "comedy"
    FESTIVAL = "festival"
    OTHER = "other"


@dataclass(frozen=True)
class EventDetails:
    """The editable data of an event (everything except its identity)."""

    code: str
    name: str
    venue: str
    category: EventCategory
    date_time: datetime
    ticket_price: Decimal
    seats_available: int


@dataclass(frozen=True)
class Event(EventDetails):
    id: str

    def has_started(self, now: datetime) -> bool:
        return now >= self.date_time

    @property
    def is_sold_out(self) -> bool:
        return self.seats_available <= 0


@dataclass(frozen=True)
class EventSearchCriteria:
    """Optional filters for searching events. ``None`` means "do not filter"."""

    name: str | None = None
    venue: str | None = None
    category: EventCategory | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    min_price: Decimal | None = None
    max_price: Decimal | None = None
    starts_after: datetime | None = None  # used to restrict results to upcoming events


class BookingStatus(StrEnum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class NewBooking:
    """Data needed to store a booking.

    Event details are copied ("snapshotted") so the booking history stays meaningful
    even if the event is later edited or deleted.
    """

    user_id: str
    event_id: str
    event_code: str
    event_name: str
    venue: str
    event_date_time: datetime
    tickets: int
    unit_price: Decimal
    total_price: Decimal
    status: BookingStatus
    booked_at: datetime
    cancelled_at: datetime | None = None


@dataclass(frozen=True)
class Booking(NewBooking):
    id: str = ""

    @property
    def is_cancelled(self) -> bool:
        return self.status is BookingStatus.CANCELLED
