"""FastAPI dependencies: the composition root that wires infrastructure into services."""

from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pymongo.asynchronous.database import AsyncDatabase

from app.core.clock import Clock, SystemClock
from app.core.config import Settings
from app.core.errors import AuthenticationError, PermissionDeniedError
from app.core.security import PasswordHasher, TokenService
from app.domain.models import User
from app.repositories.bookings import MongoBookingRepository
from app.repositories.events import MongoEventRepository
from app.repositories.users import MongoUserRepository
from app.services.auth_service import AuthService
from app.services.booking_service import BookingService
from app.services.event_service import EventService

_system_clock = SystemClock()
_bearer = HTTPBearer(auto_error=False)


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_db(request: Request) -> AsyncDatabase:
    return request.app.state.db


def get_clock() -> Clock:
    return _system_clock


SettingsDep = Annotated[Settings, Depends(get_settings)]
DbDep = Annotated[AsyncDatabase, Depends(get_db)]
ClockDep = Annotated[Clock, Depends(get_clock)]


def get_auth_service(settings: SettingsDep, db: DbDep) -> AuthService:
    tokens = TokenService(
        secret=settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
        expire_minutes=settings.access_token_expire_minutes,
    )
    hasher = PasswordHasher(rounds=settings.bcrypt_rounds)
    return AuthService(MongoUserRepository(db), hasher, tokens, settings.admin_email_set)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


async def get_current_user(
    auth: AuthServiceDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> User:
    """Resolve the user from the ``Authorization: Bearer <token>`` header."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise AuthenticationError("Not authenticated")
    return await auth.user_from_token(credentials.credentials)


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_admin(user: CurrentUser) -> User:
    if not user.is_admin:
        raise PermissionDeniedError("Admin privileges required")
    return user


AdminUser = Annotated[User, Depends(require_admin)]


def get_event_service(db: DbDep, clock: ClockDep) -> EventService:
    return EventService(MongoEventRepository(db), clock)


EventServiceDep = Annotated[EventService, Depends(get_event_service)]


def get_booking_service(db: DbDep, clock: ClockDep) -> BookingService:
    return BookingService(MongoEventRepository(db), MongoBookingRepository(db), clock)


BookingServiceDep = Annotated[BookingService, Depends(get_booking_service)]
