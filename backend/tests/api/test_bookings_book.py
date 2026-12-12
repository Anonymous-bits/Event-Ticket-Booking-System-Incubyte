"""Booking tickets and adding seats."""

import asyncio
from datetime import timedelta

import pytest

from tests.conftest import register_and_login


def book_url(event_id: str) -> str:
    return f"/api/events/{event_id}/book"


def add_seats_url(event_id: str) -> str:
    return f"/api/events/{event_id}/add-seats"


async def seats_left(client, headers, event_id: str) -> int:
    response = await client.get(f"/api/events/{event_id}", headers=headers)
    return response.json()["seats_available"]


class TestBookTickets:
    async def test_booking_creates_a_confirmed_record_and_reduces_seats(
        self, client, user_headers, create_event, clock
    ):
        event = await create_event(ticket_price=49.99, seats_available=100)

        response = await client.post(book_url(event["id"]), json={"tickets": 3}, headers=user_headers)

        assert response.status_code == 201
        booking = response.json()
        assert booking["id"]
        assert booking["event_id"] == event["id"]
        assert booking["event_name"] == event["name"]
        assert booking["event_code"] == event["code"]
        assert booking["tickets"] == 3
        assert booking["unit_price"] == 49.99
        assert booking["total_price"] == 149.97
        assert booking["status"] == "confirmed"
        assert booking["booked_at"].startswith(clock.now().strftime("%Y-%m-%dT%H:%M:%S"))
        assert booking["user_id"]
        assert await seats_left(client, user_headers, event["id"]) == 97

    async def test_user_can_book_every_remaining_seat(self, client, user_headers, create_event):
        event = await create_event(seats_available=2)

        response = await client.post(book_url(event["id"]), json={"tickets": 2}, headers=user_headers)

        assert response.status_code == 201
        assert await seats_left(client, user_headers, event["id"]) == 0

    @pytest.mark.parametrize(
        "body", [{"tickets": 0}, {"tickets": -2}, {"tickets": 1.5}, {"tickets": "2"}, {}]
    )
    async def test_invalid_ticket_count_is_rejected_and_seats_unchanged(
        self, client, user_headers, create_event, body
    ):
        event = await create_event(seats_available=10)

        response = await client.post(book_url(event["id"]), json=body, headers=user_headers)

        assert response.status_code == 422
        assert await seats_left(client, user_headers, event["id"]) == 10

    async def test_more_tickets_than_available_is_rejected_and_seats_unchanged(
        self, client, user_headers, create_event
    ):
        event = await create_event(seats_available=5)

        response = await client.post(book_url(event["id"]), json={"tickets": 6}, headers=user_headers)

        assert response.status_code == 400
        assert response.json()["detail"] == "Only 5 seats available"
        assert await seats_left(client, user_headers, event["id"]) == 5

    async def test_sold_out_event_cannot_be_booked(self, client, user_headers, create_event):
        event = await create_event(seats_available=0)

        response = await client.post(book_url(event["id"]), json={"tickets": 1}, headers=user_headers)

        assert response.status_code == 400
        assert response.json()["detail"] == "Event is sold out"

    async def test_past_event_cannot_be_booked(self, client, user_headers, create_event, clock):
        event = await create_event(date_time=(clock.now() - timedelta(minutes=1)).isoformat())

        response = await client.post(book_url(event["id"]), json={"tickets": 1}, headers=user_headers)

        assert response.status_code == 400
        assert response.json()["detail"] == "Cannot book tickets for an event that has already started"
        assert await seats_left(client, user_headers, event["id"]) == 100

    async def test_event_becomes_unbookable_once_its_start_time_passes(
        self, client, user_headers, create_event, clock
    ):
        event = await create_event(date_time=(clock.now() + timedelta(hours=1)).isoformat())
        clock.set(clock.now() + timedelta(hours=1))

        response = await client.post(book_url(event["id"]), json={"tickets": 1}, headers=user_headers)

        assert response.status_code == 400

    async def test_unknown_event_returns_404(self, client, user_headers):
        response = await client.post(
            book_url("000000000000000000000000"), json={"tickets": 1}, headers=user_headers
        )

        assert response.status_code == 404

    async def test_requires_authentication(self, client, create_event):
        event = await create_event()

        response = await client.post(book_url(event["id"]), json={"tickets": 1})

        assert response.status_code == 401

    async def test_concurrent_bookings_never_oversell(self, client, create_event):
        event = await create_event(seats_available=5)
        users = [await register_and_login(client, f"fan{i}@example.com") for i in range(10)]

        responses = await asyncio.gather(
            *(client.post(book_url(event["id"]), json={"tickets": 1}, headers=headers) for headers in users)
        )

        assert sorted(r.status_code for r in responses) == [201] * 5 + [400] * 5
        assert await seats_left(client, users[0], event["id"]) == 0


class TestAddSeats:
    async def test_admin_can_add_seats(self, client, admin_headers, create_event):
        event = await create_event(seats_available=10)

        response = await client.post(add_seats_url(event["id"]), json={"seats": 50}, headers=admin_headers)

        assert response.status_code == 200
        assert response.json()["seats_available"] == 60
        assert response.json()["sold_out"] is False

    async def test_regular_user_cannot_add_seats(self, client, user_headers, create_event):
        event = await create_event(seats_available=10)

        response = await client.post(add_seats_url(event["id"]), json={"seats": 50}, headers=user_headers)

        assert response.status_code == 403
        assert await seats_left(client, user_headers, event["id"]) == 10

    @pytest.mark.parametrize("body", [{"seats": 0}, {"seats": -5}, {"seats": 2.5}, {}])
    async def test_invalid_seat_count_is_rejected(self, client, admin_headers, create_event, body):
        event = await create_event()

        response = await client.post(add_seats_url(event["id"]), json=body, headers=admin_headers)

        assert response.status_code == 422

    async def test_cannot_add_seats_to_an_event_that_started(
        self, client, admin_headers, create_event, clock
    ):
        event = await create_event(date_time=(clock.now() - timedelta(days=1)).isoformat())

        response = await client.post(add_seats_url(event["id"]), json={"seats": 5}, headers=admin_headers)

        assert response.status_code == 400
        assert response.json()["detail"] == "Cannot add seats to an event that has already started"

    async def test_unknown_event_returns_404(self, client, admin_headers):
        response = await client.post(
            add_seats_url("000000000000000000000000"), json={"seats": 5}, headers=admin_headers
        )

        assert response.status_code == 404
