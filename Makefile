# Usage: make check            (after activating the venv)
#        make check PY=/path/to/venv/bin/python
PY ?= python3

.PHONY: check lint format-check test format

# Single entry point for the guardrails. Each step stops the run on failure,
# so the command exits non-zero if lint, formatting, or any test fails.
check:
	$(PY) -m ruff check .
	$(PY) -m black --check .
	$(PY) -m pytest

lint:
	$(PY) -m ruff check .

format-check:
	$(PY) -m black --check .

test:
	$(PY) -m pytest

# Auto-fix: applies ruff fixes and rewrites files with black.
format:
	$(PY) -m black .
	$(PY) -m ruff check --fix .
