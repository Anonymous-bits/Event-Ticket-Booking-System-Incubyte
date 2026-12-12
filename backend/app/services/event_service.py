"""Use cases for managing and browsing events."""

from collections.abc import Mapping
from dataclasses import replace
from typing import Any

from app.core.clock import Clock
from app.core.errors import BusinessRuleError, NotFoundError
from app.domain.models import Event, EventDetails, EventSearchCriteria
from app.domain.ports import EventRepository
from app.repositories.events import duplicate_code_error

EVENT_NOT_FOUND = "Event not found"


class EventService:
    def __init__(self, events: EventRepository, clock: Clock) -> None:
        self._events = events
        self._clock = clock

    async def list_upcoming(self) -> list[Event]:
        """Events that have not started yet, earliest first."""
        return await self._events.search(EventSearchCriteria(starts_after=self._clock.now()))

    async def search(self, criteria: EventSearchCriteria, include_past: bool = False) -> list[Event]:
        self._validate_ranges(criteria)
        if not include_past:
            criteria = replace(criteria, starts_after=self._clock.now())
        return await self._events.search(criteria)

    async def create(self, details: EventDetails) -> Event:
        await self._ensure_code_is_free(details.code)
        return await self._events.add(details)

    async def get(self, event_id: str) -> Event:
        event = await self._events.get(event_id)
        if event is None:
            raise NotFoundError(EVENT_NOT_FOUND)
        return event

    async def update(self, event_id: str, changes: Mapping[str, Any]) -> Event:
        if not changes:
            raise BusinessRuleError("No fields to update")
        await self.get(event_id)
        if "code" in changes:
            await self._ensure_code_is_free(changes["code"], ignore_event_id=event_id)
        updated = await self._events.update(event_id, changes)
        if updated is None:  # deleted between the read and the write
            raise NotFoundError(EVENT_NOT_FOUND)
        return updated

    async def add_seats(self, event_id: str, seats: int) -> Event:
        if seats < 1:
            raise BusinessRuleError("Number of seats to add must be at least 1")
        event = await self.get(event_id)
        if event.has_started(self._clock.now()):
            raise BusinessRuleError("Cannot add seats to an event that has already started")
        updated = await self._events.add_seats(event_id, seats)
        if updated is None:
            raise NotFoundError(EVENT_NOT_FOUND)
        return updated

    async def delete(self, event_id: str) -> None:
        if not await self._events.delete(event_id):
            raise NotFoundError(EVENT_NOT_FOUND)

    @staticmethod
    def _validate_ranges(criteria: EventSearchCriteria) -> None:
        if _both_set(criteria.min_price, criteria.max_price) and criteria.min_price > criteria.max_price:
            raise BusinessRuleError("min_price cannot be greater than max_price")
        if _both_set(criteria.date_from, criteria.date_to) and criteria.date_from > criteria.date_to:
            raise BusinessRuleError("date_from cannot be after date_to")

    async def _ensure_code_is_free(self, code: str, ignore_event_id: str | None = None) -> None:
        existing = await self._events.get_by_code(code)
        if existing is not None and existing.id != ignore_event_id:
            raise duplicate_code_error(code)


def _both_set(low: object, high: object) -> bool:
    return low is not None and high is not None
