# Agent Guidelines for `aws-regions`

This repository provides functions for querying up-to-date AWS region lists directly from botocore endpoints.

## Toolchain & Verification Commands
Always consult [`docs/agents/python-stack.md`](docs/agents/python-stack.md) for the canonical command invocations.
- Run tests: `poetry run pytest --cov=aws_regions`
- Lint: `poetry run ruff check .`
- Format check: `poetry run ruff format --check .`
- Type check: `poetry run mypy`
- Security scan: `poetry run ruff check --select S aws_regions/` and `poetry run bandit -r aws_regions -ll`
- Dependency audit: `poetry run pip-audit`
- CI (`.github/workflows/ci.yml`) runs the tests, lint and type check on Python 3.11 to 3.13, and the security scan and audit in a separate `security` job. Keep it in step with the commands above.

## Architecture & Domain Knowledge
- Review [`GLOSSARY.md`](GLOSSARY.md) for domain entity definitions before naming variables or designing features.
- Review [`docs/adr/`](docs/adr/) for architectural decisions and baseline conventions.

## Core Rules for Agent Contributions
- **Strict Verification:** Always run `poetry check`, `poetry run ruff check .`, `poetry run ruff format --check .`, `poetry run mypy`, and `poetry run pytest --cov=aws_regions` before completing any change.
- **Coverage Requirement:** Test coverage must remain at 100% (`fail_under = 100`). Branch coverage is enabled, so every branch needs a test, not just every line.
- **Test Isolation:** `get_endpoints()` is `lru_cache`d. Tests clear the cache with an autouse fixture, so never rely on test order and never call the real network (use the vcrpy cassettes in `tests/cassettes/`).
- **Python Guardrails:** Adhere to `python-zen` and `python-type-design` standards. Avoid type-check suppressions (`# type: ignore` or `# noqa`) without an explicit inline rationale.

## Release & Packaging Gotchas
- **Version lives in three files:** `pyproject.toml`, `aws_regions/__init__.py` and `python-aws-regions.spec`. Change it only with `poetry run bumpversion major|minor|patch` (configured in `.bumpversion.cfg`), never by hand.
- **Build backend is `poetry-core`:** the OBS/RPM spec (`python-aws-regions.spec`) must keep its `BuildRequires` in sync with `[build-system]` in `pyproject.toml`. OBS builds with poetry-core 1.8.1, so keep the metadata in `[tool.poetry]` (no `[project]` table or `[dependency-groups]`, see ADR 0003) and verify packaging changes with `python -m build --no-isolation` in a venv with `poetry-core==1.8.1`.
- **The sdist must contain `tests/`, `CHANGES.md` and `CONTRIBUTING.md`:** the spec runs `%pytest` in `%check` and installs `CHANGES.md`. These are listed in `[tool.poetry] include` (sdist only). After changing packaging, run `poetry build` and inspect the tarball.
- **Update `CHANGES.md`** for any user-visible behavior change.
- **Commits must be signed** (see `CONTRIBUTING.md`).
