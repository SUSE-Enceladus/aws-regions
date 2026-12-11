from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

import yaml

_SECTIONS = ("regions", "ignored_regions")


class ConfigError(Exception):
    """The configuration file exists but cannot be used."""


@dataclass(frozen=True, slots=True)
class PartitionConfig:
    regions: tuple[str, ...] = ()
    ignored_regions: tuple[str, ...] = ()


@dataclass(frozen=True)
class Config:
    partitions: Mapping[str, PartitionConfig] = field(default_factory=dict)

    @classmethod
    def load_from_file(cls, filename: str) -> "Config":
        with open(filename, "r") as fh:
            try:
                yaml_data = yaml.safe_load(fh)
            except yaml.YAMLError as exc:
                raise ConfigError(f"{filename}: invalid YAML: {exc}") from exc

        if not isinstance(yaml_data, dict):
            return cls()

        regions, ignored_regions = (
            _read_section(filename, yaml_data, section) for section in _SECTIONS
        )
        return cls(
            {
                partition: PartitionConfig(
                    regions.get(partition, ()), ignored_regions.get(partition, ())
                )
                for partition in regions.keys() | ignored_regions.keys()
            }
        )

    def get_custom_regions(self, partition: str) -> list[str]:
        return list(self._get_partition(partition).regions)

    def get_custom_ignored_regions(self, partition: str) -> list[str]:
        return list(self._get_partition(partition).ignored_regions)

    def _get_partition(self, partition: str) -> PartitionConfig:
        return self.partitions.get(partition, PartitionConfig())


def _read_section(
    filename: str, yaml_data: dict[str, Any], section: str
) -> dict[str, tuple[str, ...]]:
    """Read one top-level section, keyed by partition name.

    Partition keys may use underscores instead of dashes (``aws_us_gov``).
    """
    section_data = yaml_data.get(section)
    if not isinstance(section_data, dict):
        return {}

    result = {}
    for key, names in section_data.items():
        if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
            raise ConfigError(
                f"{filename}: {section}.{key} must be a list of region names"
            )
        result[str(key).replace("_", "-")] = tuple(names)
    return result
