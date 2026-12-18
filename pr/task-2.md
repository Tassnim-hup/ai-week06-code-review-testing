# Validate habit names and checkin days (Task 2)

Branch: `feature/task-2-validation` into `main`

## Problem
`POST /habits` accepts an empty or whitespace-only name. `POST /habits/{id}/checkin` accepts
any string as `day`, so malformed values such as `"2026-9-2"` or `"not-a-date"` are stored.
`docs/TASKS.md` item 2 asks for these to be rejected with a clear message.

## Approach
- `HabitIn.name_not_blank`: a Pydantic field validator. It rejects a name that is empty after
  `strip()` with `habit name must not be empty`.
- `CheckinIn.day_is_iso_date`: a Pydantic field validator. It first checks the string against
  `[0-9]{4}-[0-9]{2}-[0-9]{2}` with `fullmatch`, then parses it with `date.fromisoformat` so
  impossible dates like `2026-02-30` are rejected. Both failures use the same message,
  `_DAY_ERROR`.
- Both return 422 (FastAPI's default for validation errors). The brief allowed 422 or 400.
- The regex is required. `date.fromisoformat` alone accepts `20260922` and `2026-W39-2`, which
  would store values the streak logic can never match.

## Testing done
- `make check` passes on this branch: ruff, black --check, pytest (15 tests, all passing).
- Failure cases: blank and whitespace names (3 inputs) return 422 with the message; malformed
  days (7 inputs, including the two regex cases above) return 422 with the message and store
  nothing (verified by listing the habit's check-ins); a missing `name` field returns 422.
- Success cases: a normal check-in returns 200 (existing test), and a leap day `2024-02-29`
  returns 200 and is stored.

## Tradeoffs
- Names are not trimmed. `" Read "` is stored with its spaces. Trimming would change stored
  data, and the spec does not ask for it.
- Rows already in the database with malformed `day` values are not migrated or removed.
- Pydantic prefixes the message with `Value error, `. The text is still clear, so a custom
  exception handler was not added.
- This branch and the streak branch both edit the imports and the end of `main.py` and
  `test_main.py`. Merging the second PR will need a small import conflict resolution.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
