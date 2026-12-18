# Add habit streak endpoint (Task 1)

Branch: `feature/task-1-streak` into `main`

## Problem
There is no way to see how many days in a row a habit has been checked in. `docs/TASKS.md`
item 1 asks for `GET /habits/{id}/streak`: the current run of consecutive days, up to and
including today, that have a check-in.

## Approach
- `current_streak(days, today)` in `main.py` is a pure function. It takes a set of ISO day
  strings and a `today` date, and walks backwards from `today` one day at a time until a day
  is missing.
- `GET /habits/{id}/streak` returns `{"habit_id": ..., "streak": ...}`. It returns 404 with
  `"unknown habit"` for an unknown id, matching the other habit endpoints.
- Days come from `SELECT DISTINCT day`, so duplicate check-ins on one day count once.
- If there is no check-in today, the streak is 0. This is the reading of "up to and including
  today" used here. Please confirm it matches the spec.

## Testing done
- `make check` passes: ruff, black --check, and pytest (11 tests, all passing on this branch).
- Pure-function tests with a fixed `today`: a run ending today, a gap that stops the count, no
  check-in today (0), no check-ins at all (0).
- Endpoint tests: a two-day run ending today (asserts a 200 on each check-in POST), a new habit
  with no check-ins (0), duplicate same-day check-ins (1), and an unknown habit (404).

## Tradeoffs
- `date.today()` uses the server's local timezone, not the user's. A user far from the server
  sees the streak reset at server midnight.
- The endpoint tests read the wall clock. A run that crosses midnight during a test could fail.
  The pure-function tests do not have this problem.
- Zero-on-no-check-in-today is stricter than a grace period where yesterday still counts.
- Malformed `day` values stored before validation existed are ignored, because they never
  match an ISO day string. Validation is in the separate Task 2 PR.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
