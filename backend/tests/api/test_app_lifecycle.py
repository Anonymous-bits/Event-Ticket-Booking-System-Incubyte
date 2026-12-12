"""The production start-up path: connect to MongoDB and create indexes on startup."""

from fastapi.testclient import TestClient
from pymongo import MongoClient

from app.main import create_app

LIFECYCLE_DB = "event_booking_lifecycle_test"


def test_app_connects_to_mongodb_and_creates_indexes_on_startup(settings):
    app = create_app(settings=settings.model_copy(update={"mongodb_db": LIFECYCLE_DB}))

    try:
        with TestClient(app) as client:
            assert client.get("/api/health").json() == {"status": "ok"}
            login = client.post("/api/auth/login", json={"email": "x@example.com", "password": "nope"})
            assert login.status_code == 401

        with MongoClient(settings.mongodb_uri) as mongo:
            index_keys = [index["key"] for index in mongo[LIFECYCLE_DB]["events"].list_indexes()]
            assert {"code": 1} in [dict(key) for key in index_keys]
    finally:
        with MongoClient(settings.mongodb_uri) as mongo:
            mongo.drop_database(LIFECYCLE_DB)
