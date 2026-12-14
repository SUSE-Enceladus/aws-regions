# 0003. Keep Packaging Metadata Compatible with poetry-core 1.8

Date: 2026-12-14

## Status
Accepted. Amends the packaging decision in [0002](0002-tooling-packaging-and-error-handling.md).

## Context
[0002](0002-tooling-packaging-and-error-handling.md) put the metadata in the PEP 621 `[project]` table and the development tools in a PEP 735 `[dependency-groups]` table, and required `poetry-core >= 2.0.0`. The OBS build uses the distribution's `poetry-core`, which is 1.8.1. That version only reads `[tool.poetry]`, so the build failed with `The Poetry configuration is invalid: data must contain ['authors', 'description', 'name', 'version'] properties`. The `poetry-core>=2.0.0` build requirement could not be met either.

## Decision
- Metadata (`name`, `version`, `description`, `readme`, `license`, `authors`, `homepage`, `classifiers`) and dependencies live in `[tool.poetry]` and `[tool.poetry.dependencies]`.
- Development tools live in `[tool.poetry.group.dev.dependencies]`.
- `[build-system]` requires `poetry-core>=1.8.1`.
- Do not reintroduce a `[project]` table or `[dependency-groups]` until the OBS targets ship `poetry-core >= 2`.
- Poetry 2.x is still fine for development. It prints deprecation warnings for `[tool.poetry]` metadata, which are expected.

## Consequences
- Packaging changes must be checked with poetry-core 1.8.1 as well as the Poetry used for development, for example `python -m build --no-isolation` in a venv that has `poetry-core==1.8.1` installed.
- Every other part of 0002 still applies.
