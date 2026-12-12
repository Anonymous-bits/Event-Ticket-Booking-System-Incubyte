"""Browsing events: the upcoming list and the search endpoint."""

import pytest

EVENTS = "/api/events"
SEARCH = "/api/events/search"


@pytest.fixture
async def catalogue(create_event):
    """A small catalogue around the frozen clock (2030-06-01 12:00 UTC)."""
    await create_event(
        code="PAST-1",
        name="Old Rock Show",
        venue="Madison Hall",
        category="concert",
        date_time="2030-05-01T20:00:00Z",
        ticket_price=30,
    )
    await create_event(
        code="ROCK-1",
        name="Rock Night",
        venue="Madison Hall",
        category="concert",
        date_time="2030-07-15T19:30:00Z",
        ticket_price=50,
    )
    await create_event(
        code="PY-1",
        name="PyCon Summit",
        venue="Expo Center",
        category="conference",
        date_time="2030-06-20T09:00:00Z",
        ticket_price=200,
    )
    await create_event(
        code="FOOT-1",
        name="Cup Final",
        venue="National Stadium",
        category="sports",
        date_time="2030-08-01T18:00:00Z",
        ticket_price=80,
    )
    await create_event(
        code="HAM-1",
        name="Hamlet",
        venue="Globe Theatre",
        category="theatre",
        date_time="2030-09-10T19:00:00Z",
        ticket_price=65.5,
    )


def codes(response) -> list[str]:
    return [event["code"] for event in response.json()]


class TestListUpcomingEvents:
    async def test_lists_only_upcoming_events_sorted_by_date(self, client, user_headers, catalogue):
        response = await client.get(EVENTS, headers=user_headers)

        assert response.status_code == 200
        assert codes(response) == ["PY-1", "ROCK-1", "FOOT-1", "HAM-1"]

    async def test_event_that_has_already_started_is_not_listed(
        self, client, user_headers, create_event, clock
    ):
        await create_event(code="NOW-1", date_time=clock.now().isoformat())

        response = await client.get(EVENTS, headers=user_headers)

        assert codes(response) == []

    async def test_requires_authentication(self, client):
        response = await client.get(EVENTS)

        assert response.status_code == 401


class TestSearchEvents:
    async def test_without_filters_returns_all_upcoming_events(self, client, user_headers, catalogue):
        response = await client.get(SEARCH, headers=user_headers)

        assert response.status_code == 200
        assert codes(response) == ["PY-1", "ROCK-1", "FOOT-1", "HAM-1"]

    async def test_by_partial_name_case_insensitive(self, client, user_headers, catalogue):
        response = await client.get(SEARCH, params={"name": "rOcK"}, headers=user_headers)

        assert codes(response) == ["ROCK-1"]

    async def test_by_venue(self, client, user_headers, catalogue):
        response = await client.get(SEARCH, params={"venue": "stadium"}, headers=user_headers)

        assert codes(response) == ["FOOT-1"]

    async def test_by_category(self, client, user_headers, catalogue):
        response = await client.get(SEARCH, params={"category": "theatre"}, headers=user_headers)

        assert codes(response) == ["HAM-1"]

    async def test_by_date_range_inclusive(self, client, user_headers, catalogue):
        response = await client.get(
            SEARCH,
            params={"date_from": "2030-06-20T09:00:00Z", "date_to": "2030-08-01T18:00:00Z"},
            headers=user_headers,
        )

        assert codes(response) == ["PY-1", "ROCK-1", "FOOT-1"]

    async def test_by_price_range_inclusive(self, client, user_headers, catalogue):
        response = await client.get(SEARCH, params={"min_price": 50, "max_price": 80}, headers=user_headers)

        assert codes(response) == ["ROCK-1", "FOOT-1", "HAM-1"]

    async def test_filters_can_be_combined(self, client, user_headers, catalogue):
        response = await client.get(
            SEARCH, params={"venue": "madison", "max_price": 60}, headers=user_headers
        )

        assert codes(response) == ["ROCK-1"]

    async def test_past_events_can_be_included_on_request(self, client, user_headers, catalogue):
        response = await client.get(
            SEARCH, params={"venue": "madison", "include_past": "true"}, headers=user_headers
        )

        assert codes(response) == ["PAST-1", "ROCK-1"]

    async def test_regex_characters_in_text_filters_are_matched_literally(
        self, client, user_headers, catalogue
    ):
        response = await client.get(SEARCH, params={"name": "Rock (.*"}, headers=user_headers)

        assert response.status_code == 200
        assert codes(response) == []

    async def test_min_price_above_max_price_is_rejected(self, client, user_headers):
        response = await client.get(SEARCH, params={"min_price": 100, "max_price": 10}, headers=user_headers)

        assert response.status_code == 400
        assert response.json()["detail"] == "min_price cannot be greater than max_price"

    async def test_date_from_after_date_to_is_rejected(self, client, user_headers):
        response = await client.get(
            SEARCH,
            params={"date_from": "2030-09-01T00:00:00Z", "date_to": "2030-08-01T00:00:00Z"},
            headers=user_headers,
        )

        assert response.status_code == 400
        assert response.json()["detail"] == "date_from cannot be after date_to"

    async def test_unknown_category_is_rejected(self, client, user_headers):
        response = await client.get(SEARCH, params={"category": "opera-on-ice"}, headers=user_headers)

        assert response.status_code == 422

    async def test_requires_authentication(self, client):
        response = await client.get(SEARCH)

        assert response.status_code == 401
