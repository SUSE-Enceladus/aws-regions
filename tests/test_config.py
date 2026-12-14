import os

import pytest
import yaml

from aws_regions.config import Config, ConfigError, PartitionConfig

PARTITIONS = ("aws", "aws-cn", "aws-us-gov", "aws-eusc")


def write_config(tmp_path, text):
    config_file = tmp_path / "test.config"
    config_file.write_text(text)
    return str(config_file)


@pytest.mark.parametrize("partition", PARTITIONS)
def test_defaults_have_no_custom_or_ignored_regions(partition):
    config = Config()
    assert config.get_custom_regions(partition) == []
    assert config.get_custom_ignored_regions(partition) == []


def test_load_from_file():
    config_file = os.path.join(os.path.dirname(__file__), "data", "test.config")
    config = Config.load_from_file(config_file)
    assert config.get_custom_regions("aws") == ["zu-west-1"]
    assert config.get_custom_ignored_regions("aws") == ["me-central-1", "me-south-1"]


def test_get_custom_regions():
    config = Config(
        partitions={
            "aws": PartitionConfig(regions=("custom-1",)),
            "aws-cn": PartitionConfig(regions=("custom-2",)),
        }
    )
    assert config.get_custom_regions("aws") == ["custom-1"]
    assert config.get_custom_regions("aws-cn") == ["custom-2"]
    assert config.get_custom_regions("aws-us-gov") == []


def test_get_custom_ignored_regions():
    config = Config(
        partitions={
            "aws": PartitionConfig(ignored_regions=("ignored-1",)),
            "aws-cn": PartitionConfig(ignored_regions=("ignored-2",)),
        }
    )
    assert config.get_custom_ignored_regions("aws") == ["ignored-1"]
    assert config.get_custom_ignored_regions("aws-cn") == ["ignored-2"]
    assert config.get_custom_ignored_regions("aws-us-gov") == []


def test_get_custom_regions_unknown_partition():
    config = Config()
    assert config.get_custom_regions("unknown-partition") == []
    assert config.get_custom_ignored_regions("unknown-partition") == []


def test_load_from_file_combines_both_sections_per_partition(tmp_path):
    config = Config.load_from_file(
        write_config(
            tmp_path,
            "regions:\n  aws:\n    - added-1\n"
            "ignored_regions:\n  aws:\n    - removed-1\n  aws-cn:\n    - removed-2\n",
        )
    )
    assert config.get_custom_regions("aws") == ["added-1"]
    assert config.get_custom_ignored_regions("aws") == ["removed-1"]
    assert config.get_custom_regions("aws-cn") == []
    assert config.get_custom_ignored_regions("aws-cn") == ["removed-2"]


@pytest.mark.parametrize("key", ["aws_us_gov", "aws-us-gov"])
def test_load_from_file_accepts_dashed_and_underscored_partition_keys(tmp_path, key):
    config = Config.load_from_file(
        write_config(tmp_path, f"regions:\n  {key}:\n    - gov-1\n")
    )
    assert config.get_custom_regions("aws-us-gov") == ["gov-1"]


def test_load_from_empty_yaml(tmp_path):
    assert Config.load_from_file(write_config(tmp_path, "")) == Config()


def test_load_from_non_dict_yaml(tmp_path):
    assert Config.load_from_file(write_config(tmp_path, "- item1\n- item2\n")) == (
        Config()
    )


def test_load_from_yaml_with_section_that_is_not_a_mapping(tmp_path):
    assert Config.load_from_file(write_config(tmp_path, "regions:\n  - item1\n")) == (
        Config()
    )


def test_load_from_yaml_ignores_unknown_sections(tmp_path):
    config_text = "something_else:\n  aws:\n    - item1\n"
    assert Config.load_from_file(write_config(tmp_path, config_text)) == Config()


@pytest.mark.parametrize(
    "value",
    [
        pytest.param("us-east-1", id="string"),
        pytest.param("", id="empty-string"),
        pytest.param("[1, 2]", id="integers"),
        pytest.param("{a: b}", id="mapping"),
        pytest.param("~", id="null"),
    ],
)
def test_load_from_file_rejects_region_values_that_are_not_a_list_of_strings(
    tmp_path, value
):
    config_file = write_config(tmp_path, f"ignored_regions:\n  aws: {value}\n")
    with pytest.raises(ConfigError, match=r"ignored_regions\.aws"):
        Config.load_from_file(config_file)


def test_load_from_file_accepts_an_empty_list_of_regions(tmp_path):
    config = Config.load_from_file(write_config(tmp_path, "regions:\n  aws: []\n"))
    assert config.get_custom_regions("aws") == []


def test_load_from_invalid_yaml_raises_config_error_naming_the_file(tmp_path):
    broken_file = tmp_path / "broken.config"
    broken_file.write_text("regions: [unclosed\n")

    with pytest.raises(ConfigError, match="broken.config") as exc_info:
        Config.load_from_file(str(broken_file))

    assert isinstance(exc_info.value.__cause__, yaml.YAMLError)
