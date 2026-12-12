"""MongoDB implementation of the event repository."""

import re
from collections.abc import Mapping
from dataclasses import asdict
from datetime import datetime
from decimal import Decimal
from typing import Any

from bson import Decimal128
from pymongo import ASCENDING, ReturnDocument
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import DuplicateKeyError

from app.core.errors import ConflictError
from app.db import EVENTS
from app.domain.models import Event, EventCategory, EventDetails, EventSearchCriteria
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

    async def get_many(self, event_ids: list[str]) -> dict[str, Event]:
        object_ids = [oid for oid in map(to_object_id, event_ids) if oid is not None]
        if not object_ids:
            return {}
        cursor = self._collection.find({"_id": {"$in": object_ids}})
        return {str(document["_id"]): self._to_entity(document) async for document in cursor}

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

    async def reserve_seats(self, event_id: str, seats: int, now: datetime) -> Event | None:
        object_id = to_object_id(event_id)
        if object_id is None:
            return None
        # The conditions and the decrement run as one atomic operation, so two
        # concurrent bookings can never take the same seat.
        document = await self._collection.find_one_and_update(
            {"_id": object_id, "seats_available": {"$gte": seats}, "date_time": {"$gt": now}},
            {"$inc": {"seats_available": -seats}},
            return_document=ReturnDocument.AFTER,
        )
        return self._to_entity(document) if document else None

    async def add_seats(self, event_id: str, seats: int) -> Event | None:
        object_id = to_object_id(event_id)
        if object_id is None:
            return None
        document = await self._collection.find_one_and_update(
            {"_id": object_id},
            {"$inc": {"seats_available": seats}},
            return_document=ReturnDocument.AFTER,
        )
        return self._to_entity(document) if document else None

    async def search(self, criteria: EventSearchCriteria) -> list[Event]:
        cursor = self._collection.find(self._build_query(criteria)).sort(
            [("date_time", ASCENDING), ("_id", ASCENDING)]
        )
        return [self._to_entity(document) async for document in cursor]

    @staticmethod
    def _build_query(criteria: EventSearchCriteria) -> dict[str, Any]:
        query: dict[str, Any] = {}
        for field in ("name", "venue"):
            text = getattr(criteria, field)
            if text:
                # Escape user input so it is matched literally, case-insensitively.
                query[field] = {"$regex": re.escape(text), "$options": "i"}
        if criteria.category is not None:
            query["category"] = criteria.category.value

        date_filter: dict[str, Any] = {}
        if criteria.starts_after is not None:
            date_filter["$gt"] = criteria.starts_after
        if criteria.date_from is not None:
            date_filter["$gte"] = criteria.date_from
        if criteria.date_to is not None:
            date_filter["$lte"] = criteria.date_to
        if date_filter:
            query["date_time"] = date_filter

        price_filter: dict[str, Any] = {}
        if criteria.min_price is not None:
            price_filter["$gte"] = Decimal128(criteria.min_price)
        if criteria.max_price is not None:
            price_filter["$lte"] = Decimal128(criteria.max_price)
        if price_filter:
            query["ticket_price"] = price_filter
        return query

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
