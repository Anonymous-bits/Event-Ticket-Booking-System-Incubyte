# Event Ticket Booking System

A full-stack event ticket booking application built as the Incubyte TDD kata.
This repository currently contains the **backend REST API**, built with **Python, FastAPI and MongoDB**
and developed test-first (Red, Green, Refactor). The React + Tailwind frontend lives in `frontend/`
once added.

Users register and log in with JWT authentication, browse and search upcoming events, book tickets,
and view or cancel their bookings. Admins manage events and add seats.

## Contents

- [Features](#features)
- [Tech stack](#tech-stack)
- [Project structure and design](#project-structure-and-design)
- [Running locally](#running-locally)
- [Running the tests](#running-the-tests)
- [API reference](#api-reference)
- [Business rules and how they are enforced](#business-rules-and-how-they-are-enforced)
- [Screenshots](#screenshots)
- [My AI Usage](#my-ai-usage)

## Features

- Registration and login with bcrypt hashed passwords and signed, expiring JWT access tokens.
- Role based access: `user` and `admin`. E-mails listed in `ADMIN_EMAILS` become admins when they register,
  so nobody can make themselves admin through the API.
- Event management for admins: create, update (partial), delete, add seats.
- Upcoming events list, and search by name, venue, category, date range and price range (combinable).
- Ticket booking with an atomic seat reservation that cannot oversell under concurrent requests.
- "My bookings" with a `can_cancel` flag, and cancellation that returns tickets to the event exactly once.
- Consistent JSON errors: `{"detail": "<clear message>", "code": "<machine code>"}`.
- Interactive API docs at `/docs` (Swagger UI) and `/redoc`.

## Tech stack

| Concern | Choice |
| --- | --- |
| Language / framework | Python 3.11+, FastAPI |
| Database | MongoDB (official async PyMongo driver, `AsyncMongoClient`) |
| Validation | Pydantic v2 |
| Auth | PyJWT (HS256) + bcrypt |
| Tests | pytest, pytest-asyncio, httpx, pytest-cov, against a real MongoDB |
| Lint / format | ruff |

## Project structure and design

```
backend/
  app/
    main.py              # application factory, router + error handler registration, lifespan
    db.py                # collection names and index creation (unique email, unique event code)
    core/                # config, clock abstraction, domain errors, password + JWT services
    domain/
      models.py          # entities: User, Event, Booking, enums, search criteria
      booking_rules.py   # pure business rules (ticket count, past events, cancellation, totals)
      ports.py           # repository interfaces (Protocols) the services depend on
    repositories/        # MongoDB implementations of the ports
    services/            # use cases: AuthService, EventService, BookingService
    schemas/             # Pydantic request/response models
    api/
      deps.py            # dependency injection / composition root, auth + admin guards
      errors.py          # maps domain errors to HTTP responses
      routes/            # auth, events, bookings routers
  tests/
    unit/                # pure rules, security, BookingService with in-memory fakes
    api/                 # HTTP level tests against a real MongoDB test database
docs/test-report.md      # latest test run + coverage
```

Design notes:

- **Layered, SOLID architecture.** Routes are thin; they validate input with Pydantic and call a service.
  Services hold the use cases and depend on repository *interfaces* (`app/domain/ports.py`), not on MongoDB
  (Dependency Inversion). The unit tests prove this by running `BookingService` against in-memory fakes.
- **Pure business rules** live in `app/domain/booking_rules.py`, with no I/O, so they are easy to read and test.
- **Domain errors, not HTTP errors**, are raised by services (`NotFoundError`, `ConflictError`,
  `BusinessRuleError`, `PermissionDeniedError`, `AuthenticationError`). One handler turns them into responses.
- **Injectable clock.** "Now" comes from a `Clock` dependency, so time based rules (past events,
  cancellation cut-off) are tested deterministically.
- **Money as `Decimal`.** Prices are validated to 2 decimal places, stored as `Decimal128` and multiplied
  exactly (49.99 x 3 = 149.97), then returned as JSON numbers.
- **Atomic updates for consistency.** Booking uses one conditional `find_one_and_update`
  (`seats_available >= tickets AND date_time > now`, `$inc: -tickets`). Cancelling uses a conditional update
  from `confirmed` to `cancelled`, so tickets are returned at most once even with double clicks.

## Running locally

### Prerequisites

- Python 3.11 or newer
- MongoDB 6+ running locally (or Docker)

### Option A: Docker Compose (API + MongoDB)

```bash
docker compose up --build
# API:  http://localhost:8000      Docs: http://localhost:8000/docs
```

### Option B: Run the backend directly

```bash
# 1. Start MongoDB, e.g. with Docker:
docker run -d --name mongo -p 27017:27017 mongo:7

# 2. Set up the backend
cd backend
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                 # then edit JWT_SECRET and ADMIN_EMAILS

# 3. Run the API
uvicorn app.main:app --reload
# Open http://localhost:8000/docs
```

### Configuration (`backend/.env`)

| Variable | Default | Purpose |
| --- | --- | --- |
| `MONGODB_URI` | `mongodb://localhost:27017` | MongoDB connection string |
| `MONGODB_DB` | `event_booking` | Database name |
| `JWT_SECRET` | placeholder | Secret used to sign tokens. **Change it.** |
| `JWT_ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token lifetime |
| `BCRYPT_ROUNDS` | `12` | bcrypt cost factor |
| `ADMIN_EMAILS` | empty | Comma separated e-mails that receive the admin role on registration |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma separated origins allowed to call the API (the React app) |

### Creating an admin

Put the admin's e-mail in `ADMIN_EMAILS` (for example `admin@example.com`), restart the API and register
with that e-mail through `POST /api/auth/register`. The response shows `"role": "admin"`.

### Frontend

The React + Tailwind SPA is not part of this backend deliverable yet. When added under `frontend/`, it should
call the API at `http://localhost:8000` (allowed by `CORS_ORIGINS`).

## Running the tests

The tests need a running MongoDB (they use a throw-away database called `event_booking_test`;
override with `TEST_MONGODB_URI` / `TEST_MONGODB_DB`).

```bash
cd backend
pytest                                   # 122 tests
pytest --cov=app --cov-report=term       # with coverage (96% lines + branches)
ruff check app tests                     # lint
```

The latest test run is saved in [`docs/test-report.md`](docs/test-report.md), with an HTML coverage report in
`docs/coverage-html/`.

## API reference

All endpoints except register, login and health need `Authorization: Bearer <access_token>`.

### Auth

| Method | Path | Body | Response |
| --- | --- | --- | --- |
| POST | `/api/auth/register` | `{"name", "email", "password" (min 8)}` | `201` user (no password) / `409` email taken |
| POST | `/api/auth/login` | `{"email", "password"}` | `200 {"access_token", "token_type": "bearer", "user"}` / `401` |
| GET | `/api/auth/me` | | current user |

### Events (protected)

| Method | Path | Who | Notes |
| --- | --- | --- | --- |
| POST | `/api/events` | Admin | `201` event. `409` if the code already exists |
| GET | `/api/events` | Any user | Upcoming events (not yet started), earliest first |
| GET | `/api/events/search` | Any user | Query: `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price`, `include_past` |
| GET | `/api/events/{id}` | Any user | Single event |
| PUT | `/api/events/{id}` | Admin | Partial update of any field. `409` on duplicate code |
| DELETE | `/api/events/{id}` | Admin | `204` |

Event body:

```json
{
  "code": "ROCK-2030",
  "name": "Rock Night",
  "venue": "Madison Hall",
  "category": "concert",
  "date_time": "2030-07-15T19:30:00Z",
  "ticket_price": 49.99,
  "seats_available": 100
}
```

`category` is one of `concert`, `conference`, `sports`, `theatre`, `comedy`, `festival`, `other`.
Responses also contain `id`, `has_started` and `sold_out`, which the frontend uses to disable the Book button.
Dates without a timezone are treated as UTC; all dates are returned in UTC.

### Bookings (protected)

| Method | Path | Who | Body / notes |
| --- | --- | --- | --- |
| POST | `/api/events/{id}/book` | Any user | `{"tickets": 2}`, `201` booking |
| POST | `/api/events/{id}/add-seats` | Admin | `{"seats": 50}`, `200` updated event |
| GET | `/api/bookings/me` | Any user | Own bookings, newest first, each with `can_cancel` |
| POST | `/api/bookings/{id}/cancel` | Booking owner | `200` cancelled booking |

Booking response:

```json
{
  "id": "...", "user_id": "...", "event_id": "...",
  "event_code": "ROCK-2030", "event_name": "Rock Night", "venue": "Madison Hall",
  "event_date_time": "2030-07-15T19:30:00Z",
  "tickets": 3, "unit_price": 49.99, "total_price": 149.97,
  "status": "confirmed", "booked_at": "2030-06-01T12:00:00Z", "cancelled_at": null,
  "can_cancel": true
}
```

### Error format

```json
{ "detail": "Only 5 seats available", "code": "business_rule_violation" }
```

`400` business rule broken, `401` not logged in / bad token, `403` not allowed, `404` not found,
`409` conflict (duplicate e-mail or event code, booking already cancelled), `422` invalid input.

## Business rules and how they are enforced

| Rule | Where | Tests |
| --- | --- | --- |
| Unique event code on create and update (case-insensitive) | `EventService._ensure_code_is_free` + unique Mongo index | `test_events_admin.py` |
| Tickets must be a whole number >= 1 and <= seats available; seats unchanged on failure | `BookTicketsRequest` (StrictInt, ge=1), `ensure_can_book`, conditional update | `test_bookings_book.py`, `test_booking_rules.py` |
| Past (or started) events cannot be booked | `ensure_can_book` + `date_time > now` in the atomic update | `test_bookings_book.py` |
| Booking stores user, event, tickets, total = price at booking x tickets, booked time, status | `BookingService.book`, `calculate_total` | `test_bookings_book.py`, `test_bookings_manage.py` |
| Only the owner can cancel, only before the event starts, not twice; tickets go back | `ensure_can_cancel`, conditional `mark_cancelled`, `add_seats` | `test_bookings_manage.py`, `test_booking_service.py` |
| No overselling under concurrency | atomic `reserve_seats` | `test_concurrent_bookings_never_oversell` |

Decisions beyond the brief:

- Search returns upcoming events by default; `include_past=true` also returns past ones.
- Seats cannot be added to an event that has already started.
- Deleting an event keeps existing bookings (they store a snapshot of the event), and those bookings can still
  be cancelled.
- If an event is rescheduled, the cancellation cut-off uses the new start time.

## Screenshots

_Add screenshots of the frontend here once it is built (for example the events dashboard, booking dialog,
My Bookings page and admin forms)._ The Swagger UI at `/docs` can be used to explore the backend.

## My AI Usage

### Tools used

- **Claude (Anthropic), via Claude Code**: used as a pair programmer for the backend.

### How I used it

- Analysing the assessment brief and turning each requirement and business rule into a list of test cases.
- Drafting failing tests first for each feature (security, auth, event management, browsing and search, booking,
  cancellation), then generating the implementation to make them pass, followed by refactoring commits.
- Generating boilerplate: the FastAPI app factory, Pydantic schemas, MongoDB repositories, Docker files and this README.
- Suggesting the atomic `find_one_and_update` approach for seat reservation and cancellation, and the
  concurrency test that proves seats cannot be oversold.
- Reviewing test timings (which led to the configurable bcrypt cost factor) and lint fixes.

Every commit where AI was used has a `Co-Authored-By` trailer for the AI.

### Reflection

_Write your own reflection here: what AI sped up, where you had to review or correct its output, and what you
would do differently. Reviewers will discuss this with you in the interview, so it should be in your words._

The full AI chat history is in the [`prompts/`](prompts/) folder.
