# 0001. Baseline Architecture

Date: 2026-12-10

## Status
Accepted (Inferred Baseline)

## Context
`aws-regions` is a lightweight Python library designed to supply up-to-date AWS region lists by retrieving upstream endpoint data directly from `botocore`'s GitHub repository. This avoids stale region data when downstream systems depend on packaged versions of `botocore` that update infrequently.

The codebase targets Python `>=3.10` and is packaged with PEP 621 using Poetry.

## Current Architecture

### 1. Modules and Layering
- **`aws_regions/endpoints.py`**: Public API providing `get_regions(partition, config_file)` and `get_all_regions(config_file)`. Fetches upstream endpoints JSON via `requests.get()`, cached in-process via `@functools.lru_cache(maxsize=128)`.
- **`aws_regions/config.py`**: Configuration parser using Python's standard library `@dataclasses.dataclass`. Parses local YAML configuration into partition-specific custom regions and ignored regions.
- **`aws_regions/__init__.py`**: Exposes metadata (`__version__`, `__author__`, `__email__`).

### 2. External Integrations & I/O
- **Upstream Network Dependency**: Fetches `https://raw.githubusercontent.com/boto/botocore/develop/botocore/data/endpoints.json` over HTTPS via `requests`.
- **Local Filesystem**: Reads optional YAML configuration file from `~/.config/aws_regions.config` or an explicitly provided path.

### 3. Concurrency and Async
- Entirely synchronous I/O.
- In-memory caching via `@lru_cache(maxsize=128)` prevents redundant HTTP requests within a single Python process lifecycle.

### 4. Test Seams
- **`tests/test_endpoints.py`**: Uses `vcrpy` to record and replay HTTP interactions deterministically against `tests/cassettes/get_all_regions.yml`, scrubbing sensitive headers.
- **`tests/test_config.py`**: Tests configuration loading and fallback defaults against fixture files in `tests/data/test.config`.

## Hardening & Resolved Debt
- **Outbound HTTP Protection**: `requests.get()` in `get_endpoints()` specifies `timeout=30` to prevent hanging connections and calls `response.raise_for_status()` to surface HTTP errors prior to JSON deserialization.
- **Partition Lookup Safety**: `get_regions()` handles non-existent partitions gracefully (`if not partition_data: return []`), and `Config` custom region lookups provide empty list fallbacks.
- **Type Annotations**: Core functions in `endpoints.py` and `config.py` carry full parameter and return type annotations verified by Mypy under Python 3.10.
- **Defensive YAML Deserialization**: `Config.load_from_file()` validates `isinstance(yaml_data, dict)` and falls back to an empty `Config()` on empty or non-mapping files.
