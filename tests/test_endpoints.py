import pytest
import requests
import vcr

from aws_regions.config import ConfigError
from aws_regions.endpoints import get_all_regions, get_endpoints, get_regions


@pytest.fixture(autouse=True)
def clear_endpoints_cache():
    get_endpoints.cache_clear()
    yield
    get_endpoints.cache_clear()


def scrub_headers():
    def before_record_response(response):
        new_headers = {
            "Content-Encoding": response["headers"]["Content-Encoding"],
            "Content-Length": response["headers"]["Content-Length"],
            "Content-Type": response["headers"]["Content-Type"],
        }
        response["headers"] = new_headers
        return response

    return before_record_response


@vcr.use_cassette(
    "tests/cassettes/get_all_regions.yml", before_record_response=scrub_headers()
)
def test_get_all_regions():
    expected_regions = [
        "af-south-1",
        "ap-east-1",
        "ap-east-2",
        "ap-northeast-1",
        "ap-northeast-2",
        "ap-northeast-3",
        "ap-south-1",
        "ap-south-2",
        "ap-southeast-1",
        "ap-southeast-2",
        "ap-southeast-3",
        "ap-southeast-4",
        "ap-southeast-5",
        "ap-southeast-6",
        "ap-southeast-7",
        "ca-central-1",
        "ca-west-1",
        "cn-north-1",
        "cn-northwest-1",
        "eu-central-1",
        "eu-central-2",
        "eu-north-1",
        "eu-south-1",
        "eu-south-2",
        "eu-west-1",
        "eu-west-2",
        "eu-west-3",
        "eusc-de-east-1",
        "il-central-1",
        "mx-central-1",
        "sa-east-1",
        "us-east-1",
        "us-east-2",
        "us-gov-east-1",
        "us-gov-west-1",
        "us-west-1",
        "us-west-2",
        "zu-west-1",
    ]

    regions = get_all_regions(config_file="tests/data/test.config")
    regions.sort()
    assert regions == expected_regions


@vcr.use_cassette(
    "tests/cassettes/get_all_regions.yml", before_record_response=scrub_headers()
)
def test_get_all_regions_no_config():
    expected_regions = [
        "af-south-1",
        "ap-east-1",
        "ap-east-2",
        "ap-northeast-1",
        "ap-northeast-2",
        "ap-northeast-3",
        "ap-south-1",
        "ap-south-2",
        "ap-southeast-1",
        "ap-southeast-2",
        "ap-southeast-3",
        "ap-southeast-4",
        "ap-southeast-5",
        "ap-southeast-6",
        "ap-southeast-7",
        "ca-central-1",
        "ca-west-1",
        "cn-north-1",
        "cn-northwest-1",
        "eu-central-1",
        "eu-central-2",
        "eu-north-1",
        "eu-south-1",
        "eu-south-2",
        "eu-west-1",
        "eu-west-2",
        "eu-west-3",
        "eusc-de-east-1",
        "il-central-1",
        "me-central-1",
        "me-south-1",
        "mx-central-1",
        "sa-east-1",
        "us-east-1",
        "us-east-2",
        "us-gov-east-1",
        "us-gov-west-1",
        "us-west-1",
        "us-west-2",
    ]

    regions = get_all_regions(config_file="tests/data/no.config")
    regions.sort()
    assert regions == expected_regions


@vcr.use_cassette(
    "tests/cassettes/get_all_regions.yml", before_record_response=scrub_headers()
)
def test_get_regions_invalid_partition():
    assert get_regions(partition="invalid") == []


def test_get_endpoints_uses_timeout(monkeypatch):
    captured = {}

    def mock_get(url, **kwargs):
        captured.update(kwargs)

        class MockResponse:
            def raise_for_status(self):
                pass

            def json(self):
                return {"partitions": []}

        return MockResponse()

    monkeypatch.setattr(requests, "get", mock_get)
    get_endpoints()
    assert "timeout" in captured
    assert captured["timeout"] > 0


def test_get_endpoints_raises_for_status_when_http_error(monkeypatch):
    def mock_get(url, **kwargs):
        class MockResponse:
            def raise_for_status(self):
                raise requests.HTTPError("404 Client Error")

            def json(self):
                return {}

        return MockResponse()

    monkeypatch.setattr(requests, "get", mock_get)
    with pytest.raises(requests.HTTPError, match="404 Client Error"):
        get_endpoints()


@vcr.use_cassette(
    "tests/cassettes/get_all_regions.yml", before_record_response=scrub_headers()
)
def test_get_regions_returns_sorted_regions_without_duplicates(tmp_path):
    config_file = tmp_path / "aws_regions.config"
    config_file.write_text(
        "regions:\n  aws:\n    - zz-custom-1\n    - us-east-1\n"
        "ignored_regions:\n  aws:\n    - me-central-1\n"
    )

    regions = get_regions(config_file=str(config_file))

    assert regions == sorted(set(regions))
    assert regions.count("us-east-1") == 1
    assert regions[-1] == "zz-custom-1"
    assert "me-central-1" not in regions


@vcr.use_cassette(
    "tests/cassettes/get_all_regions.yml", before_record_response=scrub_headers()
)
def test_get_all_regions_keeps_partition_order_with_sorted_regions():
    regions = get_all_regions(config_file="tests/data/no.config")

    assert regions == (
        get_regions("aws", config_file="tests/data/no.config")
        + get_regions("aws-cn", config_file="tests/data/no.config")
        + get_regions("aws-us-gov", config_file="tests/data/no.config")
        + get_regions("aws-eusc", config_file="tests/data/no.config")
    )
    assert regions[0] == "af-south-1"
    assert regions[-1] == "eusc-de-east-1"


@vcr.use_cassette(
    "tests/cassettes/get_all_regions.yml", before_record_response=scrub_headers()
)
def test_get_regions_raises_config_error_for_invalid_yaml(tmp_path):
    broken_file = tmp_path / "broken.config"
    broken_file.write_text("regions: [unclosed\n")

    with pytest.raises(ConfigError, match="invalid YAML"):
        get_regions(config_file=str(broken_file))
