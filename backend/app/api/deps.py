"""FastAPI dependencies: the composition root that wires infrastructure into services."""

from fastapi import Request
from pymongo.asynchronous.database import AsyncDatabase

from app.core.clock import Clock, SystemClock
from app.core.config import Settings

_system_clock = SystemClock()


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_db(request: Request) -> AsyncDatabase:
    return request.app.state.db


def get_clock() -> Clock:
    return _system_clock
