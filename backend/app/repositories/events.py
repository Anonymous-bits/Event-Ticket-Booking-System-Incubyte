"""MongoDB implementation of the event repository."""

from collections.abc import Mapping
from dataclasses import asdict
from decimal import Decimal
from typing import Any

from bson import Decimal128
from pymongo import ReturnDocument
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import DuplicateKeyError

from app.core.errors import ConflictError
from app.db import EVENTS
from app.domain.models import Event, EventCategory, EventDetails
from app.repositories.object_ids import to_object_id


def duplicate_code_error(code: str) -> ConflictError:
    return ConflictError(f"An event with code '{code}' already exists")


class MongoEventRepository:
    def __init__(self, db: AsyncDatabase) -> None:
        self._collection = db[EVENTS]

    async def add(self, details: EventDetails) -> Event:
        document = self._to_document(asdict(details))
        try:
            result = await self._collection.insert_one(document)
        except DuplicateKeyError as exc:  # unique index protects against concurrent inserts
            raise duplicate_code_error(details.code) from exc
        document["_id"] = result.inserted_id
        return self._to_entity(document)

    async def get(self, event_id: str) -> Event | None:
        object_id = to_object_id(event_id)
        if object_id is None:
            return None
        document = await self._collection.find_one({"_id": object_id})
        return self._to_entity(document) if document else None

    async def get_by_code(self, code: str) -> Event | None:
        document = await self._collection.find_one({"code": code})
        return self._to_entity(document) if document else None

    async def update(self, event_id: str, changes: Mapping[str, Any]) -> Event | None:
        object_id = to_object_id(event_id)
        if object_id is None:
            return None
        try:
            document = await self._collection.find_one_and_update(
                {"_id": object_id},
                {"$set": self._to_document(dict(changes))},
                return_document=ReturnDocument.AFTER,
            )
        except DuplicateKeyError as exc:
            raise duplicate_code_error(str(changes.get("code"))) from exc
        return self._to_entity(document) if document else None

    async def delete(self, event_id: str) -> bool:
        object_id = to_object_id(event_id)
        if object_id is None:
            return False
        result = await self._collection.delete_one({"_id": object_id})
        return result.deleted_count == 1

    @staticmethod
    def _to_document(values: dict[str, Any]) -> dict[str, Any]:
        """Convert domain values into BSON friendly ones (Decimal -> Decimal128, enums -> str)."""
        document = dict(values)
        if isinstance(document.get("ticket_price"), Decimal):
            document["ticket_price"] = Decimal128(document["ticket_price"])
        if isinstance(document.get("category"), EventCategory):
            document["category"] = document["category"].value
        return document

    @staticmethod
    def _to_entity(document: dict[str, Any]) -> Event:
        return Event(
            id=str(document["_id"]),
            code=document["code"],
            name=document["name"],
            venue=document["venue"],
            category=EventCategory(document["category"]),
            date_time=document["date_time"],
            ticket_price=document["ticket_price"].to_decimal(),
            seats_available=document["seats_available"],
        )
