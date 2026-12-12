"""Repository interfaces the services depend on (Dependency Inversion).

The MongoDB implementations live in ``app.repositories``; any other storage could be
plugged in without touching the business logic.
"""

from typing import Protocol

from app.domain.models import User


class UserRepository(Protocol):
    async def add(self, *, name: str, email: str, password_hash: str, role: str) -> User: ...

    async def get_by_email(self, email: str) -> User | None: ...

    async def get_by_id(self, user_id: str) -> User | None: ...
