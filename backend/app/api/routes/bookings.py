"""Endpoints for the logged-in user's bookings."""

from fastapi import APIRouter

from app.api.deps import BookingServiceDep, CurrentUser
from app.schemas.bookings import BookingResponse

router = APIRouter(prefix="/api/bookings", tags=["bookings"])


@router.get("/me")
async def my_bookings(user: CurrentUser, bookings: BookingServiceDep) -> list[BookingResponse]:
    return [BookingResponse.from_view(view) for view in await bookings.list_for_user(user)]


@router.post("/{booking_id}/cancel")
async def cancel_booking(booking_id: str, user: CurrentUser, bookings: BookingServiceDep) -> BookingResponse:
    return BookingResponse.from_view(await bookings.cancel(user, booking_id))
