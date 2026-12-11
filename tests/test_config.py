import os

import pytest
import yaml

from aws_regions.config import Config, ConfigError


def test_defaults():
    config = Config()
    assert config.regions_aws == []
    assert config.regions_aws_cn == []
    assert config.regions_aws_us_gov == []
    assert config.regions_aws_eusc == []
    assert config.ignored_regions_aws == []
    assert config.ignored_regions_aws_cn == []
    assert config.ignored_regions_aws_us_gov == []
    assert config.ignored_regions_aws_eusc == []


def test_load_from_file():
    config_file = os.path.join(os.path.dirname(__file__), "data", "test.config")
    config = Config.load_from_file(config_file)
    assert config.regions_aws == ["zu-west-1"]
    assert config.ignored_regions_aws == ["me-central-1", "me-south-1"]


def test_get_custom_regions():
    config = Config(regions_aws=["custom-1"], regions_aws_cn=["custom-2"])
    assert config.get_custom_regions("aws") == ["custom-1"]
    assert config.get_custom_regions("aws-cn") == ["custom-2"]
    assert config.get_custom_regions("aws-us-gov") == []


def test_get_custom_ignored_regions():
    config = Config(
        ignored_regions_aws=["ignored-1"], ignored_regions_aws_cn=["ignored-2"]
    )
    assert config.get_custom_ignored_regions("aws") == ["ignored-1"]
    assert config.get_custom_ignored_regions("aws-cn") == ["ignored-2"]
    assert config.get_custom_ignored_regions("aws-us-gov") == []


def test_get_custom_regions_unknown_partition():
    config = Config()
    assert config.get_custom_regions("unknown-partition") == []
    assert config.get_custom_ignored_regions("unknown-partition") == []


def test_load_from_empty_yaml(tmp_path):
    empty_file = tmp_path / "empty.config"
    empty_file.write_text("")
    config = Config.load_from_file(str(empty_file))
    assert isinstance(config, Config)
    assert config.regions_aws == []


def test_load_from_non_dict_yaml(tmp_path):
    invalid_file = tmp_path / "invalid.config"
    invalid_file.write_text("- item1\n- item2\n")
    config = Config.load_from_file(str(invalid_file))
    assert isinstance(config, Config)
    assert config.regions_aws == []


def test_load_from_yaml_with_invalid_section(tmp_path):
    invalid_section_file = tmp_path / "invalid_section.config"
    invalid_section_file.write_text("regions:\n  - item1\n")
    config = Config.load_from_file(str(invalid_section_file))
    assert isinstance(config, Config)
    assert config.regions_aws == []


def test_load_from_yaml_ignores_unknown_keys(tmp_path):
    unknown_key_file = tmp_path / "unknown_key.config"
    unknown_key_file.write_text("regions:\n  unknown-partition:\n    - item1\n")
    config = Config.load_from_file(str(unknown_key_file))
    assert config == Config()


def test_load_from_invalid_yaml_raises_config_error_naming_the_file(tmp_path):
    broken_file = tmp_path / "broken.config"
    broken_file.write_text("regions: [unclosed\n")

    with pytest.raises(ConfigError, match="broken.config") as exc_info:
        Config.load_from_file(str(broken_file))

    assert isinstance(exc_info.value.__cause__, yaml.YAMLError)
