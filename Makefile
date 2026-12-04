# One command per task. Everything runs through uv, so the locked versions are always used.
UV ?= uv

# AgentDojo's own banking suite at the pinned harness version: a sanity check that the
# harness works offline. Our Arabic suite is added here once it exists (PLAN.md W2–W3).
SUITE_CHECKS ?= -v aab_v1 -ml aab.suites.banking

.PHONY: install hooks lint format typecheck test check-suites ci

install:  ## create .venv from uv.lock exactly
	$(UV) sync --frozen

hooks:  ## install the git pre-commit hook (ruff, whitespace, private-key check)
	$(UV) run pre-commit install

lint:
	$(UV) run ruff check .
	$(UV) run ruff format --check .

format:
	$(UV) run ruff check --fix .
	$(UV) run ruff format .

typecheck:
	$(UV) run pyright

test:
	$(UV) run pytest

check-suites:  ## run every ground truth offline; fails on unsolvable or non-injectable tasks
	$(UV) run aab check-suites $(SUITE_CHECKS)

ci: lint typecheck test check-suites  ## what GitHub Actions runs
