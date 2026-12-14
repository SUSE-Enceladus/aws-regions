v0.7.2
======

- Move the packaging metadata back to `[tool.poetry]` and the dev tools to
  `[tool.poetry.group.dev.dependencies]`, and require `poetry-core>=1.8.1`,
  so the package builds with the poetry-core 1.8.1 used on OBS. The
  `[project]` table needed poetry-core 2.

v0.7.1
======

- Drop poetry-core version pin in spec file

v0.7.0
======

- Drop support for Python 3.10. The minimum supported version is now 3.11.
- **Breaking:** `Config` no longer has one attribute per partition
  (`regions_aws`, `ignored_regions_aws_cn`, ...). It holds a `partitions`
  mapping of partition name to `PartitionConfig(regions, ignored_regions)`.
  `Config.get_custom_regions()` and `get_custom_ignored_regions()` are
  unchanged. Configuration files are read the same way, and partition keys
  may be written with dashes or underscores (`aws-cn` or `aws_cn`).
- Region values in a configuration file must be a list of strings, otherwise
  `ConfigError` is raised. Before, a plain string was split into characters
  and other types failed with `TypeError`.
- Require `requests>=2.32.2` and `PyYAML>=6.0`.
- `get_regions` returns the regions of a partition sorted and without
  duplicates, so the result no longer varies between runs.
  `get_all_regions` lists the partitions in a fixed order, each sorted.
- `get_endpoints` now uses a 30 second timeout and raises
  `requests.HTTPError` for HTTP error responses instead of failing later
  while parsing the body.
- `get_regions` returns an empty list for a partition that is not in the
  endpoints data instead of raising `TypeError`.
- A configuration file that is not valid YAML now raises
  `aws_regions.config.ConfigError`, naming the file, instead of leaking
  `yaml.YAMLError`. A missing file is still ignored.
- Configuration files that are empty, are not a mapping, or contain
  sections that are not mappings no longer raise; those parts are ignored.
- Migrate packaging to Poetry (`poetry-core`) and update the OBS spec build
  requirements accordingly. The sdist again includes the tests, `CHANGES.md`
  and `CONTRIBUTING.md`.

v0.6.0
======

- Adds a configuration option to ignore regions if required

v0.5.1
======

- Add missing PyYAML requirement

v0.5.0
======

- Integrate EUSC regions

v0.4.0
======

- Cast regions list to a set to remove duplicates

v0.3.0
======

- Update spec to build for one version of python

v0.2.0
======

- Migrate spec build to python 3.11
- Update vcrpy cassettes to 3.11 format
- Update compatible python versions

v0.1.2
======

- Fix python conditional in spec file using sle version.

v0.1.1
======

- Fix python conditional in spec file. Use a macro that exists in all
  python-rpm-macros versions.

v0.1.0
======

- Add config and additional regions options. This allows for the addition
  of custom regions in each partition.
- Revert to using a Python style changes file.

v0.0.4
======
  
- Add rpm-macros to build requirements in spec.

v0.0.3
======

- Add README content.
- Add packaging artifacts for OBS.

v0.0.2
======

- Fix lru_cache bug. maxsize was not optional before python 3.8.

v0.0.1
======

- Initial release.
