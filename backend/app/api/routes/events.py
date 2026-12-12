"""Event endpoints. Every route requires a logged-in user; writes require an admin."""

from fastapi import APIRouter, Response, status

from app.api.deps import AdminUser, ClockDep, CurrentUser, EventServiceDep
from app.schemas.events import EventCreate, EventResponse, EventUpdate

router = APIRouter(prefix="/api/events", tags=["events"])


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
