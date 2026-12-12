"""Load demo events so the frontend has something to show.

Usage (from the backend folder, with MongoDB running):
    python -m app.seed
Events whose code already exists are skipped, so it is safe to run repeatedly.
"""

import asyncio
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from pymongo import AsyncMongoClient

from app.core.config import get_settings
from app.core.errors import ConflictError
from app.db import ensure_indexes
from app.domain.models import EventCategory, EventDetails
from app.repositories.events import MongoEventRepository

DEMO_EVENTS = [
    ("ROCK-NIGHT", "Rock Night Live", "Madison Hall", EventCategory.CONCERT, 12, "49.99", 250),
    ("PYCON-SUMMIT", "Python Summit", "Expo Center", EventCategory.CONFERENCE, 20, "199.00", 400),
    ("CUP-FINAL", "City Cup Final", "National Stadium", EventCategory.SPORTS, 30, "80.00", 5),
    ("HAMLET", "Hamlet", "Globe Theatre", EventCategory.THEATRE, 45, "65.50", 120),
    ("STANDUP-FRI", "Friday Stand-up Special", "The Laugh Factory", EventCategory.COMEDY, 8, "25.00", 0),
    ("JAZZ-FEST", "Summer Jazz Festival", "Riverside Park", EventCategory.FESTIVAL, 60, "0", 1000),
]


async def seed() -> None:
    settings = get_settings()
    client: AsyncMongoClient = AsyncMongoClient(settings.mongodb_uri, tz_aware=True)
    db = client[settings.mongodb_db]
    await ensure_indexes(db)
    events = MongoEventRepository(db)
    now = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
    created = 0
    for code, name, venue, category, days, price, seats in DEMO_EVENTS:
        details = EventDetails(
            code=code,
            name=name,
            venue=venue,
            category=category,
            date_time=now + timedelta(days=days, hours=19 - now.hour),
            ticket_price=Decimal(price),
            seats_available=seats,
        )
        try:
            await events.add(details)
            created += 1
        except ConflictError:
            pass
    await client.close()
    print(f"Seeded {created} new event(s) into '{settings.mongodb_db}'.")


if __name__ == "__main__":  # pragma: no cover
    asyncio.run(seed())
