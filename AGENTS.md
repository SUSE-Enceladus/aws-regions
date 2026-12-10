# Agent Guidelines for `aws-regions`

This repository provides functions for querying up-to-date AWS region lists directly from botocore endpoints.

## Toolchain & Verification Commands
Always consult [`docs/agents/python-stack.md`](docs/agents/python-stack.md) for the canonical command invocations.
- Run tests: `poetry run pytest --cov=aws_regions`
- Lint: `poetry run ruff check .`
- Format check: `poetry run ruff format --check .`
- Type check: `poetry run mypy`

## Architecture & Domain Knowledge
- Review [`GLOSSARY.md`](GLOSSARY.md) for domain entity definitions before naming variables or designing features.
- Review [`docs/adr/`](docs/adr/) for architectural decisions and baseline conventions.

## Core Rules for Agent Contributions
- **Strict Verification:** Always run `poetry check`, `poetry run ruff check .`, `poetry run ruff format --check .`, `poetry run mypy`, and `poetry run pytest --cov=aws_regions` before completing any change.
- **Coverage Requirement:** Test coverage must remain at 100% (`fail_under = 100`).
- **Python Guardrails:** Adhere to `python-zen` and `python-type-design` standards. Avoid type-check suppressions (`# type: ignore` or `# noqa`) without an explicit inline rationale.
