"""MongoDB connection helpers and index setup."""

from pymongo import ASCENDING, DESCENDING
from pymongo.asynchronous.database import AsyncDatabase

USERS = "users"
EVENTS = "events"
BOOKINGS = "bookings"


async def ensure_indexes(db: AsyncDatabase) -> None:
    """Create the indexes the application relies on. Safe to call repeatedly."""
    await db[USERS].create_index([("email", ASCENDING)], unique=True)
    await db[EVENTS].create_index([("code", ASCENDING)], unique=True)
    await db[EVENTS].create_index([("date_time", ASCENDING)])
    await db[BOOKINGS].create_index([("user_id", ASCENDING), ("booked_at", DESCENDING)])
