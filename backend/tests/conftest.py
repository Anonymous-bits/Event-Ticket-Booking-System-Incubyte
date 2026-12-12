"""Shared test fixtures.

The API tests run against a real MongoDB instance (default: localhost:27017) using a
dedicated, throw-away database, because the kata requires a real database.
"""

import os
from collections.abc import AsyncIterator
from datetime import UTC, datetime

import pytest
from httpx import ASGITransport, AsyncClient
from pymongo import AsyncMongoClient
from pymongo.errors import PyMongoError

from app.api.deps import get_clock
from app.core.config import Settings
from app.db import ensure_indexes
from app.main import create_app

TEST_MONGODB_URI = os.getenv("TEST_MONGODB_URI", "mongodb://localhost:27017")
TEST_DB_NAME = os.getenv("TEST_MONGODB_DB", "event_booking_test")
ADMIN_EMAIL = "admin@example.com"


class FrozenClock:
    """A controllable clock so time based rules can be tested deterministically."""

    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now

    def set(self, now: datetime) -> None:
        self._now = now


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings(
        mongodb_uri=TEST_MONGODB_URI,
        mongodb_db=TEST_DB_NAME,
        jwt_secret="test-secret-key-that-is-long-enough-for-hs256",
        admin_emails=ADMIN_EMAIL,
    )


@pytest.fixture(scope="session")
async def mongo_client() -> AsyncIterator[AsyncMongoClient]:
    client: AsyncMongoClient = AsyncMongoClient(
        TEST_MONGODB_URI, tz_aware=True, serverSelectionTimeoutMS=2000
    )
    try:
        await client.admin.command("ping")
    except PyMongoError:  # pragma: no cover - only hit when MongoDB is not running
        await client.close()
        pytest.exit(f"MongoDB is not reachable at {TEST_MONGODB_URI}. Start it before running tests.")
    yield client
    await client.close()


@pytest.fixture
async def db(mongo_client: AsyncMongoClient):
    """A clean database for every test."""
    await mongo_client.drop_database(TEST_DB_NAME)
    database = mongo_client[TEST_DB_NAME]
    await ensure_indexes(database)
    return database


@pytest.fixture
def clock() -> FrozenClock:
    return FrozenClock(datetime(2030, 6, 1, 12, 0, tzinfo=UTC))


@pytest.fixture
def app(settings: Settings, db, clock: FrozenClock):
    application = create_app(settings=settings, database=db)
    application.dependency_overrides[get_clock] = lambda: clock
    return application


@pytest.fixture
async def client(app) -> AsyncIterator[AsyncClient]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        yield http
