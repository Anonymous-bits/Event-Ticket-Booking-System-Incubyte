"""Admin management of events: create, read one, update, delete."""

import pytest

from tests.conftest import event_payload

EVENTS = "/api/events"


class TestCreateEvent:
    async def test_admin_can_add_an_event(self, client, admin_headers):
        response = await client.post(EVENTS, json=event_payload(), headers=admin_headers)

        assert response.status_code == 201
        body = response.json()
        assert body["id"]
        assert body["code"] == "ROCK-2030"
        assert body["name"] == "Rock Night"
        assert body["venue"] == "Madison Hall"
        assert body["category"] == "concert"
        assert body["date_time"].startswith("2030-07-15T19:30:00")
        assert body["ticket_price"] == 49.99
        assert body["seats_available"] == 100
        assert body["has_started"] is False
        assert body["sold_out"] is False

    async def test_regular_user_cannot_add_an_event(self, client, user_headers):
        response = await client.post(EVENTS, json=event_payload(), headers=user_headers)

        assert response.status_code == 403
        assert response.json()["detail"] == "Admin privileges required"

    async def test_anonymous_user_cannot_add_an_event(self, client):
        response = await client.post(EVENTS, json=event_payload())

        assert response.status_code == 401

    async def test_duplicate_event_code_is_rejected_with_a_clear_error(
        self, client, admin_headers, create_event
    ):
        await create_event(code="ROCK-2030")

        response = await client.post(
            EVENTS, json=event_payload(code="ROCK-2030", name="Other"), headers=admin_headers
        )

        assert response.status_code == 409
        assert response.json()["detail"] == "An event with code 'ROCK-2030' already exists"

    async def test_event_codes_are_compared_case_insensitively(self, client, admin_headers, create_event):
        await create_event(code="ROCK-2030")

        response = await client.post(EVENTS, json=event_payload(code=" rock-2030 "), headers=admin_headers)

        assert response.status_code == 409

    @pytest.mark.parametrize(
        "overrides",
        [
            {"category": "opera-on-ice"},
            {"ticket_price": -1},
            {"ticket_price": 10.555},
            {"seats_available": -5},
            {"seats_available": 2.5},
            {"code": ""},
            {"name": "   "},
            {"date_time": "not-a-date"},
        ],
    )
    async def test_invalid_event_data_is_rejected(self, client, admin_headers, overrides):
        response = await client.post(EVENTS, json=event_payload(**overrides), headers=admin_headers)

        assert response.status_code == 422

    async def test_naive_date_time_is_treated_as_utc(self, client, create_event):
        event = await create_event(date_time="2030-07-15T19:30:00")

        assert event["date_time"] in ("2030-07-15T19:30:00Z", "2030-07-15T19:30:00+00:00")


class TestGetEvent:
    async def test_returns_a_single_event(self, client, user_headers, create_event):
        event = await create_event()

        response = await client.get(f"{EVENTS}/{event['id']}", headers=user_headers)

        assert response.status_code == 200
        assert response.json() == event

    @pytest.mark.parametrize("event_id", ["000000000000000000000000", "not-an-id"])
    async def test_unknown_event_returns_404(self, client, user_headers, event_id):
        response = await client.get(f"{EVENTS}/{event_id}", headers=user_headers)

        assert response.status_code == 404
        assert response.json()["detail"] == "Event not found"


class TestUpdateEvent:
    async def test_admin_can_update_event_details(self, client, admin_headers, create_event):
        event = await create_event()

        response = await client.put(
            f"{EVENTS}/{event['id']}",
            json={"name": "Rock Night Deluxe", "ticket_price": 59.5, "venue": "Arena"},
            headers=admin_headers,
        )

        assert response.status_code == 200
        body = response.json()
        assert body["name"] == "Rock Night Deluxe"
        assert body["ticket_price"] == 59.5
        assert body["venue"] == "Arena"
        assert body["code"] == event["code"]

    async def test_regular_user_cannot_update(self, client, user_headers, create_event):
        event = await create_event()

        response = await client.put(f"{EVENTS}/{event['id']}", json={"name": "Hacked"}, headers=user_headers)

        assert response.status_code == 403

    async def test_updating_to_an_existing_code_is_rejected(self, client, admin_headers, create_event):
        await create_event(code="JAZZ-1")
        event = await create_event(code="ROCK-1")

        response = await client.put(f"{EVENTS}/{event['id']}", json={"code": "jazz-1"}, headers=admin_headers)

        assert response.status_code == 409
        assert response.json()["detail"] == "An event with code 'JAZZ-1' already exists"

    async def test_keeping_the_same_code_is_allowed(self, client, admin_headers, create_event):
        event = await create_event(code="ROCK-1")

        response = await client.put(
            f"{EVENTS}/{event['id']}", json={"code": "ROCK-1", "name": "Renamed"}, headers=admin_headers
        )

        assert response.status_code == 200

    async def test_empty_update_is_rejected(self, client, admin_headers, create_event):
        event = await create_event()

        response = await client.put(f"{EVENTS}/{event['id']}", json={}, headers=admin_headers)

        assert response.status_code == 400
        assert response.json()["detail"] == "No fields to update"

    async def test_null_values_cannot_erase_required_fields(self, client, admin_headers, create_event):
        event = await create_event()

        response = await client.put(f"{EVENTS}/{event['id']}", json={"name": None}, headers=admin_headers)

        assert response.status_code == 422

    async def test_updating_unknown_event_returns_404(self, client, admin_headers):
        response = await client.put(
            f"{EVENTS}/000000000000000000000000", json={"name": "X"}, headers=admin_headers
        )

        assert response.status_code == 404


class TestDeleteEvent:
    async def test_admin_can_delete_an_event(self, client, admin_headers, create_event):
        event = await create_event()

        response = await client.delete(f"{EVENTS}/{event['id']}", headers=admin_headers)

        assert response.status_code == 204
        assert (await client.get(f"{EVENTS}/{event['id']}", headers=admin_headers)).status_code == 404

    async def test_regular_user_cannot_delete(self, client, user_headers, create_event):
        event = await create_event()

        response = await client.delete(f"{EVENTS}/{event['id']}", headers=user_headers)

        assert response.status_code == 403

    async def test_deleting_unknown_event_returns_404(self, client, admin_headers):
        response = await client.delete(f"{EVENTS}/000000000000000000000000", headers=admin_headers)

        assert response.status_code == 404
