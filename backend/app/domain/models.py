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
