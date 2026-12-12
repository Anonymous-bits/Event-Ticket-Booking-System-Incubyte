# Assessment criteria coverage

| Criterion from the brief | Status | How it is covered |
| --- | --- | --- |
| Backend in Python (FastAPI) | Done | `backend/app`, FastAPI app factory in `app/main.py` |
| Real database (not in-memory) | Done | MongoDB via the async PyMongo driver; tests also run against a real MongoDB |
| Register and log in | Done | `POST /api/auth/register`, `POST /api/auth/login` (+ `GET /api/auth/me`) |
| Token based auth (JWT) securing endpoints | Done | HS256 JWT with expiry; every event and booking endpoint requires a Bearer token |
| `POST /api/events` (admin) | Done | Admin guard `require_admin`; 403 for users, 401 anonymous |
| `GET /api/events` upcoming list | Done | Only events that have not started, sorted by date |
| `GET /api/events/search` by name, venue, category, date range, price range | Done | All filters optional and combinable, case-insensitive, regex-safe, inclusive ranges |
| `PUT /api/events/:id` (admin) | Done | Partial update, null values rejected |
| `DELETE /api/events/:id` (admin) | Done | 204, 404 if unknown |
| `POST /api/events/:id/book` with `{ "tickets": n }` | Done | Seats decrease atomically by n |
| `POST /api/events/:id/add-seats` with `{ "seats": n }` (admin) | Done | Atomic `$inc` |
| `GET /api/bookings/me` | Done | Own bookings, newest first, `can_cancel` flag |
| `POST /api/bookings/:id/cancel` (owner only) | Done | 403 for anyone else, including admins |
| Event fields: id, code, name, venue, category, date/time, price, seats | Done | `Event` entity and `EventResponse` |
| Unique event code on add and update, clear error | Done | Service check + unique index, `409 "An event with code 'X' already exists"` |
| Tickets whole number >= 1 and <= seats; seats unchanged on error | Done | StrictInt validation (422), `"Only N seats available"` / `"Event is sold out"` (400) |
| No booking of past events | Done | `400 "Cannot book tickets for an event that has already started"` |
| Booking record: user, event, tickets, total price at booking time, booked at, status | Done | Stored in `bookings`, Decimal totals, price snapshot |
| Cancellation: owner only, before start, returns seats, not twice | Done | 403 / 400 / 409 and seats returned exactly once (conditional update) |
| TDD with Red-Green-Refactor history | Done | `git log` shows `test:` (red) then `feat:` (green) then `refactor:` commits per feature |
| High, meaningful test coverage | Done | 122 tests, 96% line + branch coverage (`docs/test-report.md`) |
| Clean code, SOLID, documentation | Done | Layered design, repository ports (DIP), pure rule module, docstrings, ruff clean |
| Git with descriptive commits | Done | Conventional commit messages describing each step |
| AI co-author trailer on AI assisted commits | Done | Every commit ends with a `Co-Authored-By: Claude ...` trailer after two blank lines |
| README with explanation, setup, AI usage section | Done (reflection to personalise) | `README.md`; the "Reflection" paragraph must be written by the candidate |
| Test report | Done | `docs/test-report.md` (backend 122 tests, frontend 75 tests) + `docs/coverage-html/` |
| `prompts/` folder with raw AI chat history | **Candidate action** | Export the AI chat sessions unedited into `prompts/` |
| Screenshots | Done | `docs/screenshots/`, embedded in the README |
| Frontend: React, Tailwind, HTML5, CSS3 SPA | Done | `frontend/` (Vite, React 19, React Router, Tailwind 4) |
| Frontend: registration and login forms | Done | `RegisterPage`, `LoginPage`, JWT kept in localStorage, auto logout on 401 |
| Frontend: dashboard of upcoming events | Done | `EventsPage` uses `GET /api/events` |
| Frontend: search and filter | Done | `EventFilters`: name, venue, category, date range, price range, include past |
| Frontend: Book button with ticket count, disabled if sold out or started | Done | `EventCard` + `BookingModal` (live total, validation, backend errors) |
| Frontend: My Bookings with Cancel where allowed | Done | `MyBookingsPage` uses `can_cancel`, confirmation dialog |
| Frontend: admin add, update, delete events and add seats | Done | Card actions on the dashboard + `AdminPage` console, `EventFormModal`, `AddSeatsModal` |
| Frontend: appealing, responsive design | Done | Tailwind design system, mobile menu, bottom-sheet dialogs, toasts |
| Deployment (optional) | Not done | Dockerfile + docker-compose provided to make deployment easy |
