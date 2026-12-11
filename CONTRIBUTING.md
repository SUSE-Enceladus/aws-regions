Installation
============

The project is managed with [Poetry](https://python-poetry.org/).

```shell
$ git clone https://github.com/SUSE-Enceladus/aws-regions.git
$ cd aws-regions

# Create a virtual environment and install aws-regions plus the dev
# dependency group (pytest, ruff, mypy, bandit, ...) in editable mode
$ poetry install
```

Run every command below through `poetry run` (or inside `poetry shell`).

Contribution Checklist
======================

- All patches must be signed. [Signing Commits](#signing-commits)
- All contributed code must pass ruff and mypy. [Code Style](#code-style)
- All new code contributions must be accompanied by a test.
    - Tests must pass and line and branch coverage must stay at 100%.
      [Unit & Integration Tests](#unit-&-integration-tests)
- Follow Semantic Versioning. [Versions & Releases](#versions-&-releases)

Unit & Integration Tests
========================

All tests must pass and coverage must remain at 100%. Branch coverage is
enabled, so every `if` outcome needs a test. This is enforced by
`fail_under = 100` in `pyproject.toml`.

```shell
$ poetry run pytest --cov=aws_regions
```

HTTP traffic is replayed from vcrpy cassettes in `tests/cassettes/`, so the
tests need no network access.

Code Style
==========

Linting, formatting and import sorting use [ruff](https://docs.astral.sh/ruff/);
static typing uses [mypy](https://mypy-lang.org/). Both are configured in
`pyproject.toml`.

```shell
$ poetry run ruff check .
$ poetry run ruff format --check .   # drop --check to apply formatting
$ poetry run mypy
```

Avoid `# noqa` and `# type: ignore`. When one is unavoidable, add an inline
comment that explains why.

Security Checks
===============

```shell
$ poetry run ruff check --select S aws_regions/
$ poetry run bandit -r aws_regions -ll
$ poetry run pip-audit
```

Versions & Releases
===================

**aws-regions** adheres to Semantic versioning; see <http://semver.org/> for
details.

[bumpversion](https://pypi.python.org/pypi/bumpversion/) is used for
release version management, and is configured in `.bumpversion.cfg`. It
updates the version in `pyproject.toml`, `aws_regions/__init__.py` and
`python-aws-regions.spec`:

```shell
$ poetry run bumpversion major|minor|patch
$ git push --follow-tags
```

Bumpversion creates a commit with the version updated in all locations and
the annotated tag `v{version}`. Pushing a `v*` tag publishes the package to
PyPI and triggers the OBS build.

Update `CHANGES.md` before bumping the version.

Signing Commits
===============

The repository and the code base patches sent for inclusion must be GPG
signed. See the GitHub article, [Signing commits using
GPG](https://help.github.com/articles/signing-commits-using-gpg/), for
more information.
