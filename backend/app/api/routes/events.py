"""Event endpoints. Every route requires a logged-in user; writes require an admin."""

from typing import Annotated

from fastapi import APIRouter, Query, Response, status

from app.api.deps import AdminUser, BookingServiceDep, ClockDep, CurrentUser, EventServiceDep
from app.domain.models import Event
from app.schemas.bookings import AddSeatsRequest, BookingResponse, BookTicketsRequest
from app.schemas.events import EventCreate, EventResponse, EventSearchParams, EventUpdate

router = APIRouter(prefix="/api/events", tags=["events"])


def _to_responses(events: list[Event], clock: ClockDep) -> list[EventResponse]:
    now = clock.now()
    return [EventResponse.from_entity(event, now) for event in events]


@router.get("")
async def list_upcoming_events(
    _: CurrentUser, events: EventServiceDep, clock: ClockDep
) -> list[EventResponse]:
    return _to_responses(await events.list_upcoming(), clock)


# Declared before "/{event_id}" so that "search" is not captured as an id.
@router.get("/search")
async def search_events(
    params: Annotated[EventSearchParams, Query()],
    _: CurrentUser,
    events: EventServiceDep,
    clock: ClockDep,
) -> list[EventResponse]:
    found = await events.search(params.to_criteria(), include_past=params.include_past)
    return _to_responses(found, clock)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_event(
    body: EventCreate, _: AdminUser, events: EventServiceDep, clock: ClockDep
) -> EventResponse:
    event = await events.create(body.to_details())
    return EventResponse.from_entity(event, clock.now())


@router.get("/{event_id}")
async def get_event(
    event_id: str, _: CurrentUser, events: EventServiceDep, clock: ClockDep
) -> EventResponse:
    return EventResponse.from_entity(await events.get(event_id), clock.now())


@router.put("/{event_id}")
async def update_event(
    event_id: str, body: EventUpdate, _: AdminUser, events: EventServiceDep, clock: ClockDep
) -> EventResponse:
    event = await events.update(event_id, body.changes())
    return EventResponse.from_entity(event, clock.now())


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(event_id: str, _: AdminUser, events: EventServiceDep) -> Response:
    await events.delete(event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{event_id}/book", status_code=status.HTTP_201_CREATED, tags=["bookings"])
async def book_tickets(
    event_id: str,
    body: BookTicketsRequest,
    user: CurrentUser,
    bookings: BookingServiceDep,
    clock: ClockDep,
) -> BookingResponse:
    booking = await bookings.book(user, event_id, body.tickets)
    return BookingResponse.from_entity(booking, clock.now())


@router.post("/{event_id}/add-seats")
async def add_seats(
    event_id: str, body: AddSeatsRequest, _: AdminUser, events: EventServiceDep, clock: ClockDep
) -> EventResponse:
    event = await events.add_seats(event_id, body.seats)
    return EventResponse.from_entity(event, clock.now())
