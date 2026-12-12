# Event Ticket Booking System

**TicketHub** is a full-stack event ticket booking application built as the Incubyte TDD kata:

- `backend/`: REST API with **Python, FastAPI and MongoDB**
- `frontend/`: single-page app with **React, Tailwind CSS, HTML5 and CSS3** (Vite)

Both were developed test-first (Red, Green, Refactor); see the commit history.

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

Frontend:

- Login and registration forms with inline validation and the backend's error messages.
- Events dashboard with upcoming events, search by name, venue and category, plus date and price filters
  and an "include past events" option.
- A **Book tickets** button on every event that opens a dialog to choose the number of tickets with a live total.
  The button is disabled and labelled "Sold out" or "Event started" when booking is not possible.
- **My bookings** page with status badges and a **Cancel** button only on bookings that can still be cancelled
  (with a confirmation step).
- Admin tools: create, edit and delete events and add seats, both from the event cards and from a dedicated
  **Admin** console (all events, past included, with summary stats).
- Responsive layout (mobile menu, bottom-sheet dialogs), accessible dialogs and labels, toast notifications,
  session restore and automatic logout when the token expires.

## Tech stack

| Concern | Choice |
| --- | --- |
| Language / framework | Python 3.11+, FastAPI |
| Database | MongoDB (official async PyMongo driver, `AsyncMongoClient`) |
| Validation | Pydantic v2 |
| Auth | PyJWT (HS256) + bcrypt |
| Tests | pytest, pytest-asyncio, httpx, pytest-cov, against a real MongoDB |
| Lint / format | ruff |
| Frontend | React 19, React Router 7, Tailwind CSS 4, Vite |
| Frontend tests | Vitest, React Testing Library, user-event, jsdom |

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
frontend/
  src/
    api/                 # fetch client (JWT header, error parsing), one function per endpoint
    context/             # AuthContext (login/register/logout, session restore), toasts
    components/          # EventCard, BookingModal, EventFormModal, AddSeatsModal, filters, guards, ...
    pages/               # Login, Register, Events dashboard, My bookings, Admin, Not found
    utils/               # formatting, validation (mirrors backend rules), search query builder
docs/
  test-report.md         # latest backend + frontend test runs and coverage
  screenshots/           # the app in action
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

- Node.js 20.19+ (or 22.12+) and npm, for the frontend

### Option A: Docker Compose (MongoDB + API + frontend)

```bash
docker compose up --build
# App: http://localhost:5173   API: http://localhost:8000   Docs: http://localhost:8000/docs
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

# 3. (Optional) load demo events
python -m app.seed

# 4. Run the API
uvicorn app.main:app --reload
# Open http://localhost:8000/docs

# 5. In a second terminal, run the frontend
cd frontend
npm install
cp .env.example .env                 # VITE_API_URL=http://localhost:8000
npm run dev
# Open http://localhost:5173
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

### Frontend configuration (`frontend/.env`)

| Variable | Default | Purpose |
| --- | --- | --- |
| `VITE_API_URL` | `http://localhost:8000` | Backend base URL. Its origin must be listed in the backend's `CORS_ORIGINS` |
| `VITE_CURRENCY` | `USD` | Currency used to display prices (e.g. `INR`, `EUR`) |
| `VITE_LOCALE` | `en-US` | Locale for dates and prices |

The token is kept in `localStorage`; if the backend answers 401 (expired token) the app logs the user out.

## Running the tests

The tests need a running MongoDB (they use a throw-away database called `event_booking_test`;
override with `TEST_MONGODB_URI` / `TEST_MONGODB_DB`).

```bash
cd backend
pytest                                   # 122 tests
pytest --cov=app --cov-report=term       # with coverage (96% lines + branches)
ruff check app tests                     # lint

cd ../frontend
npm test                                 # 75 tests (Vitest + React Testing Library)
npm run coverage                         # 89% statements
npm run build                            # production build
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

| | |
| --- | --- |
| **Login**<br>![Login](docs/screenshots/01-login.png) | **Register**<br>![Register](docs/screenshots/02-register.png) |
| **Events dashboard** (sold-out event has a disabled button)<br>![Dashboard](docs/screenshots/03-events-dashboard.png) | **Booking dialog with live total**<br>![Booking](docs/screenshots/04-booking-dialog.png) |
| **Booking confirmed**<br>![Booked](docs/screenshots/05-booking-confirmed.png) | **Search and filter**<br>![Search](docs/screenshots/06-search-filter.png) |
| **Cancel confirmation**<br>![Cancel](docs/screenshots/07-cancel-confirm.png) | **My bookings**<br>![My bookings](docs/screenshots/08-my-bookings.png) |
| **Admin dashboard view**<br>![Admin dashboard](docs/screenshots/09-admin-dashboard.png) | **Admin console**<br>![Admin](docs/screenshots/10-admin-manage-events.png) |
| **Duplicate event code error**<br>![Duplicate](docs/screenshots/11-admin-duplicate-code-error.png) | **Add seats**<br>![Add seats](docs/screenshots/12-admin-add-seats.png) |
| **Mobile**<br>![Mobile](docs/screenshots/13-mobile-dashboard.png) | |

## My AI Usage

### Tools used

- **Claude (Anthropic), via Claude Code**: used as a pair programmer for the backend and the frontend.

### How I used it

- Analysing the assessment brief and turning each requirement and business rule into a list of test cases.
- Drafting failing tests first for each feature (security, auth, event management, browsing and search, booking,
  cancellation), then generating the implementation to make them pass, followed by refactoring commits.
- Generating boilerplate: the FastAPI app factory, Pydantic schemas, MongoDB repositories, Docker files and this README.
- Suggesting the atomic `find_one_and_update` approach for seat reservation and cancellation, and the
  concurrency test that proves seats cannot be oversold.
- Reviewing test timings (which led to the configurable bcrypt cost factor) and lint fixes.
- Building the React frontend test-first: component tests with React Testing Library were written before the
  components, then the UI was implemented and styled with Tailwind, and finally driven in a real browser
  against the running backend to capture the screenshots.

Every commit where AI was used has a `Co-Authored-By` trailer for the AI.

### Reflection

_Write your own reflection here: what AI sped up, where you had to review or correct its output, and what you
would do differently. Reviewers will discuss this with you in the interview, so it should be in your words._

The full AI chat history is in the [`prompts/`](prompts/) folder.
