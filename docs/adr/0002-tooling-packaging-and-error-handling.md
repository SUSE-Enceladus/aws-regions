# 0002. Tooling, Packaging and Error Handling

Date: 2026-12-11

## Status
Accepted. The metadata layout and the `poetry-core` requirement in section 1 were amended by [0003](0003-poetry-core-1x-compatible-metadata.md).

## Context
[0001](0001-baseline-architecture.md) describes the library as found. Since then the repository moved from `setup.py` to Poetry, gained static analysis and security tooling, and had several failure modes hardened. These decisions were made in separate commits and are collected here so that agents and contributors do not undo them.

## Decisions

### 1. Packaging and build
- Metadata lives in `pyproject.toml` (PEP 621). The build backend is `poetry-core`; development tools sit in a PEP 735 `[dependency-groups]` `dev` group.
- The package keeps a flat layout (`aws_regions/`).
- Runtime dependencies have lower bounds: `requests>=2.32.2` and `PyYAML>=6.0`. `requests` 2.31 and older fail the vcrpy cassette replay in the test suite (which the RPM `%check` runs), 2.32.0 and 2.32.1 are yanked for CVE-2024-35195, and 2.32.2 is the first release that passes. PyYAML 6.0 is the first release with a Python 3.11 wheel; the code only uses `yaml.safe_load`. There are no upper bounds.
- The minimum supported Python is 3.11 (`requires-python`, mypy `python_version`, ruff `target-version` and the CI matrix agree). It was raised from 3.10 because every `filelock` release that fixes its published advisories requires 3.11, and a 3.10-compatible lockfile cannot move past the vulnerable 4.1.x line. `filelock` is a development-only transitive dependency (`pip-audit` → `cachecontrol`), but `pip-audit` must pass in CI.
- The package is published to PyPI (wheel and sdist, trusted publishing) and to OBS as an RPM built from the sdist.
- The OBS spec runs `%pytest` in `%check` and installs `CHANGES.md`. The sdist therefore includes `tests/`, `CHANGES.md` and `CONTRIBUTING.md` through `[tool.poetry] include` with `format = "sdist"`. The wheel stays minimal.
- `python-aws-regions.spec` must declare the same build requirements as `[build-system]` (`poetry-core >= 2.0.0`).
- The version is changed only with `bumpversion` (`.bumpversion.cfg`), which updates `pyproject.toml`, `aws_regions/__init__.py` and the spec.

### 2. Quality gates
- Ruff lints (`E`, `F`, `I`) and formats. Mypy checks `aws_regions` and `tests` against Python 3.11 with `check_untyped_defs` and `warn_return_any`.
- Test coverage must stay at 100% including branches (`branch = true`, `fail_under = 100`).
- Bandit, `ruff --select S` and `pip-audit` are the security checks. In CI they run once on Python 3.13 in a `security` job separate from the 3.11 to 3.13 test matrix, so a newly published advisory fails that job without failing every test leg.
- Tests never use the network. HTTP is replayed from vcrpy cassettes, and an autouse fixture clears the `get_endpoints` `lru_cache` around each test so results do not depend on test order.

### 3. Outbound HTTP
- `get_endpoints()` calls `requests.get(..., timeout=30)` and `raise_for_status()` before parsing JSON. A failed or slow upstream raises `requests.RequestException` to the caller and is not cached, because `lru_cache` does not store exceptions.

### 4. Unknown partitions return an empty list
- `get_regions()` returns `[]` for a partition that is absent from the endpoints document. It does not raise.
- `Config.get_custom_regions()` and `Config.get_custom_ignored_regions()` return `[]` for partitions that `Config` has no field for.
- Rationale: callers can iterate over partitions, including ones that upstream has not published yet, without handling errors. This is a deliberate trade-off: a misspelled partition name fails silently. Raising `ValueError` was considered and rejected for now.

### 5. Tolerant configuration parsing
- `Config` holds a mapping of partition name to a frozen `PartitionConfig(regions, ignored_regions)`. It replaced eight per-partition fields, so a new partition needs no change to `Config`, and it removes the `dataclasses.fields()` / `callable(f.type)` lookup, which silently dropped all configuration under string annotations. Partition keys in the file may use dashes or underscores.
- `Config.load_from_file()` returns an empty `Config()` when the YAML file is empty or its top level is not a mapping, and skips sections that are not mappings and top-level sections it does not know.
- Region values must be a list of strings, otherwise `ConfigError` is raised. They are not coerced, because `list("abc")` used to turn a string into single characters.
- A missing configuration file is handled by `get_config()`, which falls back to `Config()`.
- A file that is not valid YAML raises `aws_regions.config.ConfigError` (chained from the `yaml.YAMLError`, naming the file). Falling back to an empty `Config()` was rejected: a typo in the ignore list would silently stop filtering regions.

## Consequences
- Contributors must run the verification commands in `docs/agents/python-stack.md` before finishing a change.
- Changes to packaging must be checked by building the sdist and inspecting it, since OBS builds are not run in CI.
- Behavior changes that callers can observe need a `CHANGES.md` entry.
