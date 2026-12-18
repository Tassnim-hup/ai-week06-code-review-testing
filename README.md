# Starter — Habit Tracker

A tiny FastAPI + SQLite service for habits and daily check-ins. You'll add two features
on branches, open PRs, and run an AI reviewer.

## Setup
```bash
pip install -r requirements-dev.txt   # app deps + black + ruff
pytest                                # 3 tests should pass
uvicorn main:app --reload             # http://localhost:8000  (docs at /docs)
```

## Guardrails (lint, format, tests)

`make check` is the single gate. It runs three steps in order and stops at the first failure:

| Step | Command | What it catches |
| --- | --- | --- |
| Lint | `ruff check .` | Real bugs and smells: unused imports (F401), undefined names (F821), bugbear patterns (B, e.g. mutable defaults), pycodestyle errors and warnings (E, W), unsorted imports (I). Rules and line length (88) are in `pyproject.toml`. |
| Format | `black --check .` | Any file black would rewrite: spacing, quotes, wrapping, trailing commas. Nothing is changed; the check only fails. |
| Tests | `pytest` | Behaviour regressions: any failing test makes pytest exit non-zero, which fails `make check`. |

```bash
make check                          # run all three (exit code 0 = pass)
make lint                           # ruff only
make format-check                   # black --check only
make format                         # auto-fix: black rewrites files, then ruff --fix
make check PY=/path/to/venv/bin/python   # use a specific interpreter
```

`make check` returns a non-zero exit code on any failure, so it can be used as a CI step or a
pre-PR check. Lint and format checks do not prove the code is correct; tests do not prove it
is well styled. Run all three.

Setup detail: `habits.db` is created in this folder when the app is imported. It is listed in
`.gitignore`, and the tests share it, so each test uses fresh habit ids rather than assuming an
empty table.

## Endpoints
- `POST /habits` `{ "name": ... }`
- `GET /habits`
- `POST /habits/{id}/checkin` `{ "day": "2026-09-22" }`
- `GET /habits/{id}/checkins`

## Files
- `main.py` — the app
- `test_main.py` — pytest suite
- `docs/TASKS.md` — the two features to implement
