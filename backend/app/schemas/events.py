"""Request and response bodies for the event endpoints."""

from datetime import datetime
from decimal import Decimal
from typing import Annotated, Any

from pydantic import (
    AfterValidator,
    BaseModel,
    Field,
    PlainSerializer,
    StrictInt,
    StringConstraints,
    model_validator,
)

from app.core.clock import as_utc
from app.domain.models import Event, EventCategory, EventDetails

EventCode = Annotated[
    str, StringConstraints(strip_whitespace=True, to_upper=True, min_length=1, max_length=30)
]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
UtcDateTime = Annotated[datetime, AfterValidator(as_utc)]
Price = Annotated[Decimal, Field(ge=0, max_digits=10, decimal_places=2)]
SeatCount = Annotated[StrictInt, Field(ge=0)]
# Money is handled as Decimal internally but exposed as a JSON number for convenience.
MoneyOut = Annotated[Decimal, PlainSerializer(float, return_type=float)]


class EventCreate(BaseModel):
    code: EventCode
    name: Text
    venue: Text
    category: EventCategory
    date_time: UtcDateTime
    ticket_price: Price
    seats_available: SeatCount

    def to_details(self) -> EventDetails:
        return EventDetails(**self.model_dump())


class EventUpdate(BaseModel):
    """Partial update: only the provided fields are changed."""

    code: EventCode | None = None
    name: Text | None = None
    venue: Text | None = None
    category: EventCategory | None = None
    date_time: UtcDateTime | None = None
    ticket_price: Price | None = None
    seats_available: SeatCount | None = None

    @model_validator(mode="before")
    @classmethod
    def reject_explicit_nulls(cls, data: Any) -> Any:
        if isinstance(data, dict):
            nulls = sorted(key for key, value in data.items() if value is None)
            if nulls:
                raise ValueError(f"Fields cannot be null: {', '.join(nulls)}")
        return data

    def changes(self) -> dict[str, Any]:
        return self.model_dump(exclude_unset=True)


class EventResponse(BaseModel):
    id: str
    code: str
    name: str
    venue: str
    category: EventCategory
    date_time: datetime
    ticket_price: MoneyOut
    seats_available: int
    has_started: bool
    sold_out: bool

    @classmethod
    def from_entity(cls, event: Event, now: datetime) -> "EventResponse":
        return cls(
            id=event.id,
            code=event.code,
            name=event.name,
            venue=event.venue,
            category=event.category,
            date_time=event.date_time,
            ticket_price=event.ticket_price,
            seats_available=event.seats_available,
            has_started=event.has_started(now),
            sold_out=event.is_sold_out,
        )
