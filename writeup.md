# Week 6 writeup: AI Code Review & Testing (Habit Tracker)

Student: Tassnim ghellab — ID 2309115423

## Guardrail setup

Files: `pyproject.toml` (ruff and black config, pytest config), `Makefile`, `requirements-dev.txt`,
`.gitignore`. Full command table is in `README.md`.

| Command | What it runs | What it catches |
| --- | --- | --- |
| `make check` | `ruff check .`, then `black --check .`, then `pytest` | Any of the three failing. Stops at the first failure and exits non-zero. |
| `make lint` | `ruff check .` | Unused imports, undefined names, bugbear patterns (B), pycodestyle (E, W), import order (I). |
| `make format-check` | `black --check .` | Files black would reformat. Nothing is changed. |
| `make format` | `black .`, then `ruff check --fix .` | Applies the formatting and the auto-fixable lint rules. |
| `make test` | `pytest` | Failing tests. |

Baseline results on the starter, before my changes:
- `pytest`: 3 passed.
- `ruff check .`: 2 errors, E501 (lines 78 and 82 of `main.py` over 88 columns).
- `black --check .`: `main.py` would be reformatted.

After the changes, `make check` exits 0 with 15 tests passing on the validation branch and 11
on the streak branch.

Failing-build demonstration, run in a scratch copy outside the submission folder (the real
submission has no failing test):
- Added `assert 1 == 2`: pytest reports `1 failed, 3 passed`. `make check` exits 2 (make's code
  for a failed recipe).
- Added an unused `import os`: ruff reports F401 and `make check` exits 2.
- Added `x  =  1`: black reports it would reformat the file and `make check` exits 2.
- Clean copy: `make check` exits 0.

## Feature branches and review notes

Both features are on branches created from `main` in `starter/`. The full notes are in
`REVIEW_NOTES.md`, and the PR descriptions are in `pr/task-1.md` and `pr/task-2.md`.

- **Task 1, Streak** (`feature/task-1-streak`): `GET /habits/{id}/streak`. Review found a
  long line (E501, fixed by formatting) and two check-in POSTs in the tests whose status was not
  asserted (fixed). Open decisions for the student: a streak of 0 when there is no check-in
  today, and server-local time.
- **Task 2, Validation** (`feature/task-2-validation`): blank names and malformed days return 422.
  The first draft used only `date.fromisoformat`, which accepts `20260922` and `2026-W39-2`.
  Probing the running app showed the bug; lint and the first tests did not. Fixed with a strict
  regex and regression tests. Ruff B904 was fixed with `from None`, and a duplicated message was
  moved into one constant.

The two branches conflict on the imports and the end of `main.py`/`test_main.py`, so the second
PR merge needs a small manual resolution.

## NOT DONE

- **Opening the GitHub PRs.** Not done. The repo has no remote and nothing was pushed, per the
  rules for this task.
- **Running an AI reviewer (CodeRabbit or another).** Not done. It needs a GitHub-connected
  account and a public repository. No AI review comments exist, and none are reported here.
- **Commit links.** Not available, since there is no GitHub repository.
- **Human-vs-AI comparison.** Not done. It depends on the AI review output above.

## What I learned

Guardrails and review caught different things: `make check` found the E501, B904, and formatting
problems mechanically, while the bug that mattered (`fromisoformat` accepting the compact date
form) passed lint and the first tests and only showed up when I probed the endpoint. Lint and
tests check style and the cases you thought to write, not the whole input space, so I need to
probe the inputs myself. The agent-written first drafts were mostly correct, but my line-by-line
review still found an unchecked test write and a duplicated message, so reading the diff is not
optional. I have not yet received an AI review, so I cannot judge how far to trust one. My working
rule is to trust AI review on the patterns that linters already cover, and to check any behavioural
claim by running it.
