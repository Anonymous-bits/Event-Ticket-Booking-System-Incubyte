"""Repository interfaces the services depend on (Dependency Inversion).

The MongoDB implementations live in ``app.repositories``; any other storage could be
plugged in without touching the business logic.
"""

from collections.abc import Mapping
from typing import Any, Protocol

from app.domain.models import Event, EventDetails, EventSearchCriteria, User


class UserRepository(Protocol):
    async def add(self, *, name: str, email: str, password_hash: str, role: str) -> User: ...

    async def get_by_email(self, email: str) -> User | None: ...

    async def get_by_id(self, user_id: str) -> User | None: ...


class EventRepository(Protocol):
    async def add(self, details: EventDetails) -> Event: ...

    async def get(self, event_id: str) -> Event | None: ...

    async def get_by_code(self, code: str) -> Event | None: ...

    async def update(self, event_id: str, changes: Mapping[str, Any]) -> Event | None: ...

    async def delete(self, event_id: str) -> bool: ...

    async def search(self, criteria: EventSearchCriteria) -> list[Event]:
        """Return matching events ordered by date (earliest first)."""
        ...
