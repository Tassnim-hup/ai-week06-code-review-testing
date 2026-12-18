# Review notes

Manual line-by-line review of each feature diff, done by the student after the agent-written
implementation. Line numbers refer to the file on the feature branch named in each section.

## Task 1: Streak (`feature/task-1-streak`)

Endpoint: `GET /habits/{id}/streak`. Logic lives in `current_streak(days, today)` in `main.py`.

1. **`get_streak`, habit lookup line (E501).** The line copied from `add_checkin` was 89
   columns in the first draft, over ruff's 88 limit (line 115 after formatting). `make check` failed on it. Fixed by running
   `make format` (black reflowed the call). No behaviour change.

2. **`test_main.py` lines 65 and 83, unchecked check-in writes.** The endpoint tests posted
   check-ins without asserting the status code. A failed write would still have let the test
   reach the streak assertion, so the test could pass or fail for the wrong reason. Fixed by
   asserting `200` on every check-in POST.

3. **`main.py` line 123, `date.today()` uses the server's local date.** The streak boundary is
   server-local midnight, not the user's timezone. The spec does not define a timezone, so this
   is left as-is and flagged as a tradeoff. Not fixed.

4. **`test_main.py` lines 59-70, endpoint tests depend on the wall clock.** The tests compute
   "today" with `date.today()` separately from the server. A run that crosses midnight between
   the POSTs and the GET could fail. The pure-function tests (`current_streak` with a fixed
   `TODAY`) avoid this. Residual risk accepted; not fixed.

5. **Spec ambiguity: no check-in today.** The spec says "up to and including today". The
   implementation returns 0 when today has no check-in, even if yesterday does. A grace period
   (yesterday still counts) is a valid reading and was not chosen. Flagged for the student to
   confirm. Covered by `test_current_streak_zero_when_no_checkin_today`.

## Task 2: Validation (`feature/task-2-validation`)

Rules: habit names must not be blank; checkin `day` must be a real `YYYY-MM-DD` date. Both
return 422 with a message.

1. **`CheckinIn.day_is_iso_date` (first draft), `date.fromisoformat` accepts other formats.**
   The first draft validated `day` only with `date.fromisoformat`. Probing the running app showed
   `"20260922"` and `"2026-W39-2"` returned 200 and were stored. The streak logic compares
   against `YYYY-MM-DD` strings, so those rows would never match. Neither lint nor the existing
   tests caught this. Fixed by adding `_ISO_DAY` (line 23), a `fullmatch` on
   `[0-9]{4}-[0-9]{2}-[0-9]{2}` run before the date parse (line 71). `[0-9]` rather than `\d`
   so non-ASCII digits are also rejected. Added regression tests for both inputs in
   `test_checkin_rejects_malformed_day`.

2. **`main.py` line 76, missing exception chaining (ruff B904).** The `except ValueError`
   re-raised a new `ValueError` without `from`. Fixed with `from None`, so the traceback no
   longer shows the parse error as the cause.

3. **`main.py` lines 24, 72, 76, duplicated error string.** The same message was typed in two
   places, so they could drift. Extracted to `_DAY_ERROR` (line 24).

4. **`main.py` line 58, whitespace-trimming not applied.** Names are rejected only when blank
   after `strip()`. Names with surrounding spaces, such as `" Read "`, are stored unchanged. The
   spec does not ask for trimming and it would change stored data, so it is left as-is and
   flagged as a tradeoff.

5. **Pre-existing data.** Rows already in `checkins` that were written before validation may
   have malformed `day` values. This change does not migrate or delete them. The streak code
   ignores them because they never match a `YYYY-MM-DD` day.

6. **Error message format.** Pydantic prefixes the message with `Value error, `. The message is
   still clear, so it was not changed to a custom error handler.

## Guardrail findings (both branches)

`make check` caught three issues during the work: E501 on Task 1 (item 1 above), B904 on Task 2
(item 2 above), and the black reformat of `main.py` on the starter itself, which was committed
separately as "Format main.py with black".
