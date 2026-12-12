# Test Report

Generated on 2026-12-12.

| Suite | Tests | Result | Coverage |
| --- | --- | --- | --- |
| Backend (pytest, real MongoDB 8.3) | 122 | all passed | 96% lines + branches |
| Frontend (Vitest + Testing Library) | 75 | all passed | 89% statements, 87% branches |

The frontend was also exercised end to end in a real browser (Chrome) against the running backend; see the screenshots in [`screenshots/`](screenshots/).

## Backend

```bash
cd backend
pytest -v --cov=app --cov-report=term --cov-report=html:../docs/coverage-html
```

HTML coverage report: [`coverage-html/index.html`](coverage-html/index.html).

```text
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.1.1, pluggy-1.6.0 -- /usr/local/bin/python
rootdir: backend
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.15.1, asyncio-1.5.0, cov-7.1.0
asyncio: mode=Mode.AUTO, debug=False, asyncio_default_fixture_loop_scope=session, asyncio_default_test_loop_scope=session
collecting ... collected 122 items

tests/api/test_app_lifecycle.py::test_app_connects_to_mongodb_and_creates_indexes_on_startup PASSED [  0%]
tests/api/test_auth.py::TestRegister::test_registers_a_new_user_without_exposing_the_password PASSED [  1%]
tests/api/test_auth.py::TestRegister::test_email_is_stored_in_lower_case PASSED [  2%]
tests/api/test_auth.py::TestRegister::test_configured_admin_email_gets_the_admin_role PASSED [  3%]
tests/api/test_auth.py::TestRegister::test_duplicate_email_is_rejected PASSED [  4%]
tests/api/test_auth.py::TestRegister::test_invalid_email_is_rejected PASSED [  4%]
tests/api/test_auth.py::TestRegister::test_short_password_is_rejected PASSED [  5%]
tests/api/test_auth.py::TestLogin::test_returns_a_bearer_token_and_the_user PASSED [  6%]
tests/api/test_auth.py::TestLogin::test_wrong_password_is_rejected PASSED [  7%]
tests/api/test_auth.py::TestLogin::test_unknown_email_is_rejected_with_the_same_message PASSED [  8%]
tests/api/test_auth.py::TestCurrentUser::test_returns_the_logged_in_user PASSED [  9%]
tests/api/test_auth.py::TestCurrentUser::test_requires_a_token PASSED    [  9%]
tests/api/test_auth.py::TestCurrentUser::test_rejects_an_invalid_token PASSED [ 10%]
tests/api/test_bookings_book.py::TestBookTickets::test_booking_creates_a_confirmed_record_and_reduces_seats PASSED [ 11%]
tests/api/test_bookings_book.py::TestBookTickets::test_user_can_book_every_remaining_seat PASSED [ 12%]
tests/api/test_bookings_book.py::TestBookTickets::test_invalid_ticket_count_is_rejected_and_seats_unchanged[body0] PASSED [ 13%]
tests/api/test_bookings_book.py::TestBookTickets::test_invalid_ticket_count_is_rejected_and_seats_unchanged[body1] PASSED [ 13%]
tests/api/test_bookings_book.py::TestBookTickets::test_invalid_ticket_count_is_rejected_and_seats_unchanged[body2] PASSED [ 14%]
tests/api/test_bookings_book.py::TestBookTickets::test_invalid_ticket_count_is_rejected_and_seats_unchanged[body3] PASSED [ 15%]
tests/api/test_bookings_book.py::TestBookTickets::test_invalid_ticket_count_is_rejected_and_seats_unchanged[body4] PASSED [ 16%]
tests/api/test_bookings_book.py::TestBookTickets::test_more_tickets_than_available_is_rejected_and_seats_unchanged PASSED [ 17%]
tests/api/test_bookings_book.py::TestBookTickets::test_sold_out_event_cannot_be_booked PASSED [ 18%]
tests/api/test_bookings_book.py::TestBookTickets::test_past_event_cannot_be_booked PASSED [ 18%]
tests/api/test_bookings_book.py::TestBookTickets::test_event_becomes_unbookable_once_its_start_time_passes PASSED [ 19%]
tests/api/test_bookings_book.py::TestBookTickets::test_unknown_event_returns_404 PASSED [ 20%]
tests/api/test_bookings_book.py::TestBookTickets::test_requires_authentication PASSED [ 21%]
tests/api/test_bookings_book.py::TestBookTickets::test_concurrent_bookings_never_oversell PASSED [ 22%]
tests/api/test_bookings_book.py::TestAddSeats::test_admin_can_add_seats PASSED [ 22%]
tests/api/test_bookings_book.py::TestAddSeats::test_regular_user_cannot_add_seats PASSED [ 23%]
tests/api/test_bookings_book.py::TestAddSeats::test_invalid_seat_count_is_rejected[body0] PASSED [ 24%]
tests/api/test_bookings_book.py::TestAddSeats::test_invalid_seat_count_is_rejected[body1] PASSED [ 25%]
tests/api/test_bookings_book.py::TestAddSeats::test_invalid_seat_count_is_rejected[body2] PASSED [ 26%]
tests/api/test_bookings_book.py::TestAddSeats::test_invalid_seat_count_is_rejected[body3] PASSED [ 27%]
tests/api/test_bookings_book.py::TestAddSeats::test_cannot_add_seats_to_an_event_that_started PASSED [ 27%]
tests/api/test_bookings_book.py::TestAddSeats::test_unknown_event_returns_404 PASSED [ 28%]
tests/api/test_bookings_manage.py::TestMyBookings::test_lists_only_my_bookings_newest_first PASSED [ 29%]
tests/api/test_bookings_manage.py::TestMyBookings::test_new_user_has_no_bookings PASSED [ 30%]
tests/api/test_bookings_manage.py::TestMyBookings::test_cancelled_bookings_are_still_listed PASSED [ 31%]
tests/api/test_bookings_manage.py::TestMyBookings::test_flags_bookings_that_can_still_be_cancelled PASSED [ 31%]
tests/api/test_bookings_manage.py::TestMyBookings::test_total_price_keeps_the_price_at_booking_time PASSED [ 32%]
tests/api/test_bookings_manage.py::TestMyBookings::test_requires_authentication PASSED [ 33%]
tests/api/test_bookings_manage.py::TestCancelBooking::test_owner_can_cancel_and_tickets_return_to_the_event PASSED [ 34%]
tests/api/test_bookings_manage.py::TestCancelBooking::test_other_user_cannot_cancel PASSED [ 35%]
tests/api/test_bookings_manage.py::TestCancelBooking::test_even_an_admin_cannot_cancel_someone_elses_booking PASSED [ 36%]
tests/api/test_bookings_manage.py::TestCancelBooking::test_booking_cannot_be_cancelled_twice PASSED [ 36%]
tests/api/test_bookings_manage.py::TestCancelBooking::test_cannot_cancel_after_the_event_started PASSED [ 37%]
tests/api/test_bookings_manage.py::TestCancelBooking::test_uses_the_current_event_time_if_the_event_was_rescheduled PASSED [ 38%]
tests/api/test_bookings_manage.py::TestCancelBooking::test_booking_for_a_deleted_event_can_still_be_cancelled PASSED [ 39%]
tests/api/test_bookings_manage.py::TestCancelBooking::test_unknown_booking_returns_404[000000000000000000000000] PASSED [ 40%]
tests/api/test_bookings_manage.py::TestCancelBooking::test_unknown_booking_returns_404[nope] PASSED [ 40%]
tests/api/test_bookings_manage.py::TestCancelBooking::test_requires_authentication PASSED [ 41%]
tests/api/test_events_admin.py::TestCreateEvent::test_admin_can_add_an_event PASSED [ 42%]
tests/api/test_events_admin.py::TestCreateEvent::test_regular_user_cannot_add_an_event PASSED [ 43%]
tests/api/test_events_admin.py::TestCreateEvent::test_anonymous_user_cannot_add_an_event PASSED [ 44%]
tests/api/test_events_admin.py::TestCreateEvent::test_duplicate_event_code_is_rejected_with_a_clear_error PASSED [ 45%]
tests/api/test_events_admin.py::TestCreateEvent::test_event_codes_are_compared_case_insensitively PASSED [ 45%]
tests/api/test_events_admin.py::TestCreateEvent::test_invalid_event_data_is_rejected[overrides0] PASSED [ 46%]
tests/api/test_events_admin.py::TestCreateEvent::test_invalid_event_data_is_rejected[overrides1] PASSED [ 47%]
tests/api/test_events_admin.py::TestCreateEvent::test_invalid_event_data_is_rejected[overrides2] PASSED [ 48%]
tests/api/test_events_admin.py::TestCreateEvent::test_invalid_event_data_is_rejected[overrides3] PASSED [ 49%]
tests/api/test_events_admin.py::TestCreateEvent::test_invalid_event_data_is_rejected[overrides4] PASSED [ 50%]
tests/api/test_events_admin.py::TestCreateEvent::test_invalid_event_data_is_rejected[overrides5] PASSED [ 50%]
tests/api/test_events_admin.py::TestCreateEvent::test_invalid_event_data_is_rejected[overrides6] PASSED [ 51%]
tests/api/test_events_admin.py::TestCreateEvent::test_invalid_event_data_is_rejected[overrides7] PASSED [ 52%]
tests/api/test_events_admin.py::TestCreateEvent::test_naive_date_time_is_treated_as_utc PASSED [ 53%]
tests/api/test_events_admin.py::TestGetEvent::test_returns_a_single_event PASSED [ 54%]
tests/api/test_events_admin.py::TestGetEvent::test_unknown_event_returns_404[000000000000000000000000] PASSED [ 54%]
tests/api/test_events_admin.py::TestGetEvent::test_unknown_event_returns_404[not-an-id] PASSED [ 55%]
tests/api/test_events_admin.py::TestUpdateEvent::test_admin_can_update_event_details PASSED [ 56%]
tests/api/test_events_admin.py::TestUpdateEvent::test_regular_user_cannot_update PASSED [ 57%]
tests/api/test_events_admin.py::TestUpdateEvent::test_updating_to_an_existing_code_is_rejected PASSED [ 58%]
tests/api/test_events_admin.py::TestUpdateEvent::test_keeping_the_same_code_is_allowed PASSED [ 59%]
tests/api/test_events_admin.py::TestUpdateEvent::test_empty_update_is_rejected PASSED [ 59%]
tests/api/test_events_admin.py::TestUpdateEvent::test_null_values_cannot_erase_required_fields PASSED [ 60%]
tests/api/test_events_admin.py::TestUpdateEvent::test_updating_unknown_event_returns_404 PASSED [ 61%]
tests/api/test_events_admin.py::TestDeleteEvent::test_admin_can_delete_an_event PASSED [ 62%]
tests/api/test_events_admin.py::TestDeleteEvent::test_regular_user_cannot_delete PASSED [ 63%]
tests/api/test_events_admin.py::TestDeleteEvent::test_deleting_unknown_event_returns_404 PASSED [ 63%]
tests/api/test_events_browse.py::TestListUpcomingEvents::test_lists_only_upcoming_events_sorted_by_date PASSED [ 64%]
tests/api/test_events_browse.py::TestListUpcomingEvents::test_event_that_has_already_started_is_not_listed PASSED [ 65%]
tests/api/test_events_browse.py::TestListUpcomingEvents::test_requires_authentication PASSED [ 66%]
tests/api/test_events_browse.py::TestSearchEvents::test_without_filters_returns_all_upcoming_events PASSED [ 67%]
tests/api/test_events_browse.py::TestSearchEvents::test_by_partial_name_case_insensitive PASSED [ 68%]
tests/api/test_events_browse.py::TestSearchEvents::test_by_venue PASSED  [ 68%]
tests/api/test_events_browse.py::TestSearchEvents::test_by_category PASSED [ 69%]
tests/api/test_events_browse.py::TestSearchEvents::test_by_date_range_inclusive PASSED [ 70%]
tests/api/test_events_browse.py::TestSearchEvents::test_by_price_range_inclusive PASSED [ 71%]
tests/api/test_events_browse.py::TestSearchEvents::test_filters_can_be_combined PASSED [ 72%]
tests/api/test_events_browse.py::TestSearchEvents::test_past_events_can_be_included_on_request PASSED [ 72%]
tests/api/test_events_browse.py::TestSearchEvents::test_regex_characters_in_text_filters_are_matched_literally PASSED [ 73%]
tests/api/test_events_browse.py::TestSearchEvents::test_min_price_above_max_price_is_rejected PASSED [ 74%]
tests/api/test_events_browse.py::TestSearchEvents::test_date_from_after_date_to_is_rejected PASSED [ 75%]
tests/api/test_events_browse.py::TestSearchEvents::test_unknown_category_is_rejected PASSED [ 76%]
tests/api/test_events_browse.py::TestSearchEvents::test_requires_authentication PASSED [ 77%]
tests/api/test_health.py::test_health_endpoint_reports_ok PASSED         [ 77%]
tests/unit/test_booking_rules.py::TestCalculateTotal::test_multiplies_ticket_price_by_number_of_tickets_exactly PASSED [ 78%]
tests/unit/test_booking_rules.py::TestCalculateTotal::test_free_events_cost_nothing PASSED [ 79%]
tests/unit/test_booking_rules.py::TestEnsureCanBook::test_accepts_a_valid_request PASSED [ 80%]
tests/unit/test_booking_rules.py::TestEnsureCanBook::test_rejects_less_than_one_ticket[0] PASSED [ 81%]
tests/unit/test_booking_rules.py::TestEnsureCanBook::test_rejects_less_than_one_ticket[-1] PASSED [ 81%]
tests/unit/test_booking_rules.py::TestEnsureCanBook::test_rejects_more_tickets_than_seats_available PASSED [ 82%]
tests/unit/test_booking_rules.py::TestEnsureCanBook::test_rejects_a_sold_out_event PASSED [ 83%]
tests/unit/test_booking_rules.py::TestEnsureCanBook::test_rejects_an_event_that_already_started PASSED [ 84%]
tests/unit/test_booking_rules.py::TestEnsureCanCancel::test_owner_can_cancel_before_the_event PASSED [ 85%]
tests/unit/test_booking_rules.py::TestEnsureCanCancel::test_other_users_cannot_cancel PASSED [ 86%]
tests/unit/test_booking_rules.py::TestEnsureCanCancel::test_cannot_cancel_twice PASSED [ 86%]
tests/unit/test_booking_rules.py::TestEnsureCanCancel::test_cannot_cancel_once_the_event_started PASSED [ 87%]
tests/unit/test_booking_service.py::test_lost_race_for_the_last_seats_reports_a_clear_error PASSED [ 88%]
tests/unit/test_booking_service.py::test_event_deleted_during_booking_returns_not_found PASSED [ 89%]
tests/unit/test_booking_service.py::test_reservation_rejected_for_unexpected_reason_gives_generic_error PASSED [ 90%]
tests/unit/test_booking_service.py::test_seats_are_given_back_if_the_booking_cannot_be_saved PASSED [ 90%]
tests/unit/test_booking_service.py::test_concurrent_double_cancel_returns_seats_only_once PASSED [ 91%]
tests/unit/test_booking_service.py::test_list_uses_the_snapshot_time_when_the_event_was_deleted PASSED [ 92%]
tests/unit/test_security.py::TestPasswordHasher::test_hash_is_not_the_plain_password PASSED [ 93%]
tests/unit/test_security.py::TestPasswordHasher::test_verify_accepts_the_correct_password PASSED [ 94%]
tests/unit/test_security.py::TestPasswordHasher::test_verify_rejects_a_wrong_password PASSED [ 95%]
tests/unit/test_security.py::TestPasswordHasher::test_configured_cost_factor_is_used PASSED [ 95%]
tests/unit/test_security.py::TestPasswordHasher::test_verify_returns_false_for_a_malformed_hash PASSED [ 96%]
tests/unit/test_security.py::TestTokenService::test_issued_token_decodes_to_the_same_subject PASSED [ 97%]
tests/unit/test_security.py::TestTokenService::test_token_signed_with_another_secret_is_rejected PASSED [ 98%]
tests/unit/test_security.py::TestTokenService::test_expired_token_is_rejected PASSED [ 99%]
tests/unit/test_security.py::TestTokenService::test_garbage_token_is_rejected PASSED [100%]

================================ tests coverage ================================
_______________ coverage: platform linux, python 3.13.18-final-0 _______________

Name                              Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------------------------------
app/__init__.py                       0      0      0      0   100%
app/api/__init__.py                   0      0      0      0   100%
app/api/deps.py                      47      1      4      0    98%   34
app/api/errors.py                     9      0      0      0   100%
app/api/routes/__init__.py            0      0      0      0   100%
app/api/routes/auth.py               15      0      0      0   100%
app/api/routes/bookings.py           10      0      0      0   100%
app/api/routes/events.py             39      0      0      0   100%
app/core/__init__.py                  0      0      0      0   100%
app/core/clock.py                    11      1      2      0    92%   19
app/core/config.py                   22      0      0      0   100%
app/core/errors.py                   21      0      0      0   100%
app/core/security.py                 35      1      2      1    95%   54
app/db.py                            10      0      0      0   100%
app/domain/__init__.py                0      0      0      0   100%
app/domain/booking_rules.py          24      0     14      0   100%
app/domain/models.py                 76      0      0      0   100%
app/domain/ports.py                  13      0      0      0   100%
app/main.py                          37      2      4      1    93%   28-29
app/repositories/__init__.py          0      0      0      0   100%
app/repositories/bookings.py         38      1      4      1    95%   45
app/repositories/events.py          109      8     36      4    92%   33-34, 59, 66-67, 73, 80, 93
app/repositories/object_ids.py        7      0      0      0   100%
app/repositories/users.py            30      3      2      1    88%   28-29, 40
app/schemas/__init__.py               0      0      0      0   100%
app/schemas/auth.py                  21      0      0      0   100%
app/schemas/bookings.py              29      0      0      0   100%
app/schemas/events.py                65      0      4      1    99%   58->62
app/services/__init__.py              0      0      0      0   100%
app/services/auth_service.py         32      1      6      1    95%   51
app/services/booking_service.py      68      0     14      0   100%
app/services/event_service.py        63      3     24      3    93%   49, 54, 60
-----------------------------------------------------------------------------
TOTAL                               831     21    116     13    96%
Coverage HTML written to dir ../docs/coverage-html
============================= 122 passed in 10.71s =============================
```

## Frontend

```bash
cd frontend
npm test            # or: npm run coverage
```

```text

 RUN  v5.1.2 frontend
      Coverage enabled with v8


 Test Files  15 passed (15)
      Tests  75 passed (75)
   Start at  13:58:02
   Duration  6.91s (environment 47%, tests 28%, setup 13%, import 6%, worker 3%, transform 3%)

Environment  jsdom was created 15 times · 7.70s total, 47% of tracked time
             create it once per worker with pool: 'vmThreads' (keeps per-file isolation) or isolate: false (shares it across files)
             learn more: https://vitest.dev/guide/improving-performance#test-environments

[34m % [39m[2mCoverage report from [22m[33mv8[39m
-------------------|---------|----------|---------|---------|-------------------
File               | % Stmts | % Branch | % Funcs | % Lines | Uncovered Line #s 
-------------------|---------|----------|---------|---------|-------------------
All files          |   89.24 |     87.4 |   78.61 |   90.81 |                   
 src/api           |   74.07 |    87.87 |   39.13 |   72.34 |                   
  client.js        |   96.96 |    93.54 |   85.71 |     100 | 29-30             
  endpoints.js     |   18.75 |        0 |       0 |   18.75 | 6-8,12-19,23-24   
 src/components    |   89.01 |    87.25 |    82.6 |   90.78 |                   
  ...eatsModal.jsx |   93.33 |      100 |     100 |   92.85 | 22                
  BookingModal.jsx |   86.36 |      100 |    62.5 |   85.71 | 50,64,73          
  ...irmDialog.jsx |   77.77 |      100 |     100 |   77.77 | 16-17             
  EventCard.jsx    |     100 |    94.11 |     100 |     100 | 38                
  EventFilters.jsx |   71.42 |     62.5 |   66.66 |   72.72 | 19-20,63          
  ...FormModal.jsx |   97.22 |       95 |     100 |     100 | 64                
  Modal.jsx        |     100 |       60 |     100 |     100 | 8-14              
  Navbar.jsx       |   71.42 |     87.5 |      50 |   76.92 | 20,27,52          
  RouteGuards.jsx  |   84.61 |       80 |     100 |     100 | 10,31             
  ui.jsx           |     100 |     90.9 |     100 |     100 | 57                
  ...inActions.jsx |   91.66 |       80 |      80 |    90.9 | 29,51             
 src/context       |   88.13 |    84.61 |      80 |   97.91 |                   
  AuthContext.jsx  |   97.22 |       90 |     100 |     100 | 64                
  ToastContext.jsx |   73.91 |    66.66 |   54.54 |   93.75 | 43                
 src/pages         |   90.17 |    87.03 |      85 |   91.08 |                   
  AdminPage.jsx    |    90.9 |       90 |      90 |      90 | 18,96             
  EventsPage.jsx   |      76 |    77.77 |    62.5 |   79.16 | 28,41-43,88       
  ...kingsPage.jsx |    91.3 |    93.75 |   81.81 |      90 | 26,99             
  RegisterPage.jsx |   95.45 |    83.33 |     100 |     100 | 19                
 src/utils         |     100 |    88.46 |     100 |     100 |                   
  search.js        |     100 |       90 |     100 |     100 | 21                
  validation.js    |     100 |    84.37 |     100 |     100 | 10,20,29,34,37    
-------------------|---------|----------|---------|---------|-------------------

=============================== Coverage summary ===============================
Statements   : 89.24% ( 423/474 )
Branches     : 87.4% ( 222/254 )
Functions    : 78.61% ( 136/173 )
Lines        : 90.81% ( 366/403 )
================================================================================
```
