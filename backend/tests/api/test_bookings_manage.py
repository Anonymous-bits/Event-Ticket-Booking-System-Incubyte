"""Viewing and cancelling the logged-in user's bookings."""

from datetime import timedelta

import pytest

MY_BOOKINGS = "/api/bookings/me"


def cancel_url(booking_id: str) -> str:
    return f"/api/bookings/{booking_id}/cancel"


@pytest.fixture
def book(client):
    async def _book(event_id: str, headers: dict, tickets: int = 2) -> dict:
        response = await client.post(
            f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers
        )
        assert response.status_code == 201, response.text
        return response.json()

    return _book


async def seats_left(client, headers, event_id: str) -> int:
    return (await client.get(f"/api/events/{event_id}", headers=headers)).json()["seats_available"]


class TestMyBookings:
    async def test_lists_only_my_bookings_newest_first(
        self, client, user_headers, other_user_headers, create_event, book, clock
    ):
        first = await create_event(code="A-1")
        second = await create_event(code="B-1")
        await book(first["id"], user_headers)
        clock.set(clock.now() + timedelta(minutes=5))
        await book(second["id"], user_headers, tickets=1)
        await book(first["id"], other_user_headers)

        response = await client.get(MY_BOOKINGS, headers=user_headers)

        assert response.status_code == 200
        assert [b["event_code"] for b in response.json()] == ["B-1", "A-1"]

    async def test_new_user_has_no_bookings(self, client, user_headers):
        response = await client.get(MY_BOOKINGS, headers=user_headers)

        assert response.json() == []

    async def test_cancelled_bookings_are_still_listed(self, client, user_headers, create_event, book):
        event = await create_event()
        booking = await book(event["id"], user_headers)
        await client.post(cancel_url(booking["id"]), headers=user_headers)

        bookings = (await client.get(MY_BOOKINGS, headers=user_headers)).json()

        assert bookings[0]["status"] == "cancelled"
        assert bookings[0]["can_cancel"] is False

    async def test_flags_bookings_that_can_still_be_cancelled(
        self, client, user_headers, create_event, book, clock
    ):
        event = await create_event(date_time=(clock.now() + timedelta(hours=2)).isoformat())
        await book(event["id"], user_headers)

        assert (await client.get(MY_BOOKINGS, headers=user_headers)).json()[0]["can_cancel"] is True
        clock.set(clock.now() + timedelta(hours=3))
        assert (await client.get(MY_BOOKINGS, headers=user_headers)).json()[0]["can_cancel"] is False

    async def test_total_price_keeps_the_price_at_booking_time(
        self, client, admin_headers, user_headers, create_event, book
    ):
        event = await create_event(ticket_price=20)
        await book(event["id"], user_headers, tickets=2)

        await client.put(f"/api/events/{event['id']}", json={"ticket_price": 99}, headers=admin_headers)
        booking = (await client.get(MY_BOOKINGS, headers=user_headers)).json()[0]

        assert booking["unit_price"] == 20
        assert booking["total_price"] == 40

    async def test_requires_authentication(self, client):
        assert (await client.get(MY_BOOKINGS)).status_code == 401


class TestCancelBooking:
    async def test_owner_can_cancel_and_tickets_return_to_the_event(
        self, client, user_headers, create_event, book, clock
    ):
        event = await create_event(seats_available=10)
        booking = await book(event["id"], user_headers, tickets=4)

        response = await client.post(cancel_url(booking["id"]), headers=user_headers)

        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "cancelled"
        assert body["cancelled_at"].startswith(clock.now().strftime("%Y-%m-%dT%H:%M:%S"))
        assert body["can_cancel"] is False
        assert await seats_left(client, user_headers, event["id"]) == 10

    async def test_other_user_cannot_cancel(
        self, client, user_headers, other_user_headers, create_event, book
    ):
        event = await create_event(seats_available=10)
        booking = await book(event["id"], user_headers, tickets=4)

        response = await client.post(cancel_url(booking["id"]), headers=other_user_headers)

        assert response.status_code == 403
        assert response.json()["detail"] == "You can only cancel your own bookings"
        assert await seats_left(client, user_headers, event["id"]) == 6

    async def test_even_an_admin_cannot_cancel_someone_elses_booking(
        self, client, user_headers, admin_headers, create_event, book
    ):
        event = await create_event()
        booking = await book(event["id"], user_headers)

        response = await client.post(cancel_url(booking["id"]), headers=admin_headers)

        assert response.status_code == 403

    async def test_booking_cannot_be_cancelled_twice(self, client, user_headers, create_event, book):
        event = await create_event(seats_available=10)
        booking = await book(event["id"], user_headers, tickets=4)
        await client.post(cancel_url(booking["id"]), headers=user_headers)

        response = await client.post(cancel_url(booking["id"]), headers=user_headers)

        assert response.status_code == 409
        assert response.json()["detail"] == "Booking is already cancelled"
        assert await seats_left(client, user_headers, event["id"]) == 10

    async def test_cannot_cancel_after_the_event_started(
        self, client, user_headers, create_event, book, clock
    ):
        event = await create_event(
            seats_available=10, date_time=(clock.now() + timedelta(hours=1)).isoformat()
        )
        booking = await book(event["id"], user_headers, tickets=4)
        clock.set(clock.now() + timedelta(hours=1))

        response = await client.post(cancel_url(booking["id"]), headers=user_headers)

        assert response.status_code == 400
        assert response.json()["detail"] == "Bookings cannot be cancelled after the event has started"
        assert await seats_left(client, user_headers, event["id"]) == 6

    async def test_uses_the_current_event_time_if_the_event_was_rescheduled(
        self, client, admin_headers, user_headers, create_event, book, clock
    ):
        event = await create_event(date_time=(clock.now() + timedelta(days=5)).isoformat())
        booking = await book(event["id"], user_headers)
        new_time = (clock.now() + timedelta(hours=1)).isoformat()
        await client.put(f"/api/events/{event['id']}", json={"date_time": new_time}, headers=admin_headers)
        clock.set(clock.now() + timedelta(hours=2))

        response = await client.post(cancel_url(booking["id"]), headers=user_headers)

        assert response.status_code == 400

    async def test_booking_for_a_deleted_event_can_still_be_cancelled(
        self, client, admin_headers, user_headers, create_event, book
    ):
        event = await create_event()
        booking = await book(event["id"], user_headers)
        await client.delete(f"/api/events/{event['id']}", headers=admin_headers)

        response = await client.post(cancel_url(booking["id"]), headers=user_headers)

        assert response.status_code == 200
        assert response.json()["status"] == "cancelled"

    @pytest.mark.parametrize("booking_id", ["000000000000000000000000", "nope"])
    async def test_unknown_booking_returns_404(self, client, user_headers, booking_id):
        response = await client.post(cancel_url(booking_id), headers=user_headers)

        assert response.status_code == 404
        assert response.json()["detail"] == "Booking not found"

    async def test_requires_authentication(self, client, user_headers, create_event, book):
        event = await create_event()
        booking = await book(event["id"], user_headers)

        assert (await client.post(cancel_url(booking["id"]))).status_code == 401
