"""Repository interfaces the services depend on (Dependency Inversion).

The MongoDB implementations live in ``app.repositories``; any other storage could be
plugged in without touching the business logic.
"""

from collections.abc import Mapping
from datetime import datetime
from typing import Any, Protocol

from app.domain.models import Booking, Event, EventDetails, EventSearchCriteria, NewBooking, User


class UserRepository(Protocol):
    async def add(self, *, name: str, email: str, password_hash: str, role: str) -> User: ...

    async def get_by_email(self, email: str) -> User | None: ...

    async def get_by_id(self, user_id: str) -> User | None: ...


class EventRepository(Protocol):
    async def add(self, details: EventDetails) -> Event: ...

    async def get(self, event_id: str) -> Event | None: ...

    async def get_by_code(self, code: str) -> Event | None: ...

    async def get_many(self, event_ids: list[str]) -> dict[str, Event]:
        """Events keyed by id; unknown ids are simply missing from the result."""
        ...

    async def update(self, event_id: str, changes: Mapping[str, Any]) -> Event | None: ...

    async def delete(self, event_id: str) -> bool: ...

    async def search(self, criteria: EventSearchCriteria) -> list[Event]:
        """Return matching events ordered by date (earliest first)."""
        ...

    async def reserve_seats(self, event_id: str, seats: int, now: datetime) -> Event | None:
        """Atomically take ``seats`` from an upcoming event.

        Returns the updated event, or ``None`` when the event does not exist, has
        started, or does not have enough seats left.
        """
        ...

    async def add_seats(self, event_id: str, seats: int) -> Event | None:
        """Atomically add ``seats``; returns ``None`` if the event does not exist."""
        ...


class BookingRepository(Protocol):
    async def add(self, booking: NewBooking) -> Booking: ...

    async def get(self, booking_id: str) -> Booking | None: ...

    async def list_for_user(self, user_id: str) -> list[Booking]:
        """Bookings of a user, newest first."""
        ...

    async def mark_cancelled(self, booking_id: str, at: datetime) -> Booking | None:
        """Atomically move a confirmed booking to cancelled.

        Returns ``None`` if the booking was not in the confirmed state (e.g. it was
        cancelled concurrently), which guarantees seats are only returned once.
        """
        ...
