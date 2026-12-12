"""MongoDB implementation of the user repository."""

from datetime import UTC, datetime

from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import DuplicateKeyError

from app.core.errors import ConflictError
from app.db import USERS
from app.domain.models import Role, User
from app.repositories.object_ids import to_object_id


class MongoUserRepository:
    def __init__(self, db: AsyncDatabase) -> None:
        self._collection = db[USERS]

    async def add(self, *, name: str, email: str, password_hash: str, role: str) -> User:
        document = {
            "name": name,
            "email": email,
            "password_hash": password_hash,
            "role": role,
            "created_at": datetime.now(UTC),
        }
        try:
            result = await self._collection.insert_one(document)
        except DuplicateKeyError as exc:  # unique index on e-mail guards against races
            raise ConflictError("Email is already registered") from exc
        document["_id"] = result.inserted_id
        return self._to_entity(document)

    async def get_by_email(self, email: str) -> User | None:
        document = await self._collection.find_one({"email": email})
        return self._to_entity(document) if document else None

    async def get_by_id(self, user_id: str) -> User | None:
        object_id = to_object_id(user_id)
        if object_id is None:
            return None
        document = await self._collection.find_one({"_id": object_id})
        return self._to_entity(document) if document else None

    @staticmethod
    def _to_entity(document: dict) -> User:
        return User(
            id=str(document["_id"]),
            name=document["name"],
            email=document["email"],
            password_hash=document["password_hash"],
            role=Role(document["role"]),
            created_at=document["created_at"],
        )
