"""MongoDB implementation of the booking repository."""

from dataclasses import asdict
from datetime import datetime
from typing import Any

from bson import Decimal128
from pymongo import DESCENDING, ReturnDocument
from pymongo.asynchronous.database import AsyncDatabase

from app.db import BOOKINGS
from app.domain.models import Booking, BookingStatus, NewBooking
from app.repositories.object_ids import to_object_id


class MongoBookingRepository:
    def __init__(self, db: AsyncDatabase) -> None:
        self._collection = db[BOOKINGS]

    async def add(self, booking: NewBooking) -> Booking:
        document = asdict(booking)
        document["status"] = booking.status.value
        document["unit_price"] = Decimal128(booking.unit_price)
        document["total_price"] = Decimal128(booking.total_price)
        result = await self._collection.insert_one(document)
        document["_id"] = result.inserted_id
        return self._to_entity(document)

    async def get(self, booking_id: str) -> Booking | None:
        object_id = to_object_id(booking_id)
        if object_id is None:
            return None
        document = await self._collection.find_one({"_id": object_id})
        return self._to_entity(document) if document else None

    async def list_for_user(self, user_id: str) -> list[Booking]:
        cursor = self._collection.find({"user_id": user_id}).sort(
            [("booked_at", DESCENDING), ("_id", DESCENDING)]
        )
        return [self._to_entity(document) async for document in cursor]

    async def mark_cancelled(self, booking_id: str, at: datetime) -> Booking | None:
        object_id = to_object_id(booking_id)
        if object_id is None:
            return None
        document = await self._collection.find_one_and_update(
            {"_id": object_id, "status": BookingStatus.CONFIRMED.value},
            {"$set": {"status": BookingStatus.CANCELLED.value, "cancelled_at": at}},
            return_document=ReturnDocument.AFTER,
        )
        return self._to_entity(document) if document else None

    @staticmethod
    def _to_entity(document: dict[str, Any]) -> Booking:
        return Booking(
            id=str(document["_id"]),
            user_id=document["user_id"],
            event_id=document["event_id"],
            event_code=document["event_code"],
            event_name=document["event_name"],
            venue=document["venue"],
            event_date_time=document["event_date_time"],
            tickets=document["tickets"],
            unit_price=document["unit_price"].to_decimal(),
            total_price=document["total_price"].to_decimal(),
            status=BookingStatus(document["status"]),
            booked_at=document["booked_at"],
            cancelled_at=document.get("cancelled_at"),
        )
