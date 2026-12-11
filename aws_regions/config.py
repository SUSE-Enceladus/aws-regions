import dataclasses
from dataclasses import dataclass, field

import yaml


class ConfigError(Exception):
    """The configuration file exists but cannot be used."""


@dataclass
class Config:
    regions_aws: list = field(default_factory=list)
    regions_aws_cn: list = field(default_factory=list)
    regions_aws_us_gov: list = field(default_factory=list)
    regions_aws_eusc: list = field(default_factory=list)
    ignored_regions_aws: list = field(default_factory=list)
    ignored_regions_aws_cn: list = field(default_factory=list)
    ignored_regions_aws_us_gov: list = field(default_factory=list)
    ignored_regions_aws_eusc: list = field(default_factory=list)

    @classmethod
    def load_from_file(cls, filename: str) -> "Config":
        with open(filename, "r") as fh:
            try:
                yaml_data = yaml.safe_load(fh)
            except yaml.YAMLError as exc:
                raise ConfigError(f"{filename}: invalid YAML: {exc}") from exc

        if not isinstance(yaml_data, dict):
            return cls()

        attrs = {}
        fields = {}

        for f in dataclasses.fields(cls):
            fields[f.name] = f.type

        for section, section_data in yaml_data.items():
            if not isinstance(section_data, dict):
                continue
            for k, v in section_data.items():
                attr = f"{section}_{k}"
                attr_type = fields.get(attr, None)
                if callable(attr_type):
                    attrs[attr] = attr_type(v)

        return cls(**attrs)

    def get_custom_regions(self, partition: str) -> list[str]:
        regions: list[str] = getattr(self, f"regions_{partition.replace('-', '_')}", [])
        return regions

    def get_custom_ignored_regions(self, partition: str) -> list[str]:
        regions: list[str] = getattr(
            self, f"ignored_regions_{partition.replace('-', '_')}", []
        )
        return regions
