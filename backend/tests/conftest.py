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
        bcrypt_rounds=4,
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


async def register_and_login(client: AsyncClient, email: str, name: str = "Test User") -> dict:
    """Register a user and return ready to use ``Authorization`` headers."""
    password = "password123"
    await client.post("/api/auth/register", json={"name": name, "email": email, "password": password})
    response = await client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
async def admin_headers(client: AsyncClient) -> dict:
    return await register_and_login(client, ADMIN_EMAIL, name="Admin")


@pytest.fixture
async def user_headers(client: AsyncClient) -> dict:
    return await register_and_login(client, "alice@example.com", name="Alice")


@pytest.fixture
async def other_user_headers(client: AsyncClient) -> dict:
    return await register_and_login(client, "bob@example.com", name="Bob")


def event_payload(**overrides) -> dict:
    """A valid event body; the default date is in the future relative to the frozen clock."""
    payload = {
        "code": "ROCK-2030",
        "name": "Rock Night",
        "venue": "Madison Hall",
        "category": "concert",
        "date_time": "2030-07-15T19:30:00Z",
        "ticket_price": 49.99,
        "seats_available": 100,
    }
    payload.update(overrides)
    return payload


@pytest.fixture
def create_event(client: AsyncClient, admin_headers: dict):
    """Factory fixture: create an event through the API as admin and return its JSON."""

    async def _create(**overrides) -> dict:
        response = await client.post("/api/events", json=event_payload(**overrides), headers=admin_headers)
        assert response.status_code == 201, response.text
        return response.json()

    return _create
