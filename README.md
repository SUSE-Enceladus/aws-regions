[![Continuous testing & Linting](https://github.com/SUSE-Enceladus/aws-regions/actions/workflows/ci.yml/badge.svg)](https://github.com/SUSE-Enceladus/aws-regions/actions/workflows/ci.yml)

Overview
========

This package provides a very simple API for retrieving the most up-to-date
region list. The region info is pulled from the botocore Github project so
this requires a network connection. The advantage to using botocore directly
is that the region list is not reliant on the botocore version which is
installed. This can be an issue if you are using system packages for example,
which may get updates very infrequently and thus may be missing new regions.


Requirements
============

- requests
- PyYAML

Installation
============

```shell
pip install aws-regions
```

Usage
=====

There are two main functions in aws-regions. The first function will provide
a list of regions based on the AWS partition. By default this is this public
AWS partition:

```python
from aws_regions.endpoints import get_regions


# Defaults to "aws" partition
regions = get_regions()

# "aws-cn" partition
cn_region = get_regions(partition="aws-cn")
```

The second function will return a list of all regions from all four
partitions:

```python
from aws_regions.endpoints import get_all_regions

all_regions = get_all_regions()  # From aws, aws-cn, aws-us-gov and aws-eusc
```

Configuration
=============

Regions can be added to or removed from the results with an optional YAML
configuration file. By default it is read from `~/.config/aws_regions.config`.
A different path can be passed with the `config_file` argument of
`get_regions` and `get_all_regions`. If the file does not exist it is ignored.

The `regions` section adds regions and the `ignored_regions` section removes
them. Each section is keyed by partition name (`aws`, `aws-cn`, `aws-us-gov`
or `aws-eusc`). Dashes in a partition name may be written as underscores, so
`aws-cn` and `aws_cn` are equivalent:

```yaml
regions:
  aws:
    - zu-west-1
  aws-us-gov:
    - us-gov-custom-1
ignored_regions:
  aws:
    - me-central-1
    - me-south-1
  aws_cn:
    - cn-northwest-1
```

Each partition value must be a list of region names. A configuration file
that is not valid YAML, or that has a value that is not a list of strings,
raises `aws_regions.config.ConfigError`.

Unknown partitions return an empty list from `get_regions`. Regions are
returned sorted and without duplicates.

Issues/Enhancements
===================

Please submit issues and requests to
[Github](https://github.com/SUSE-Enceladus/aws-regions/issues).

Contributing
============

Contributions to **aws-regions** are welcome and encouraged. See
[CONTRIBUTING](https://github.com/SUSE-Enceladus/aws-regions/blob/main/CONTRIBUTING.md)
for info on getting started.

License
=======

Copyright (c) 2021 SUSE LLC.

Distributed under the terms of MIT license, see
[LICENSE](https://github.com/SUSE-Enceladus/aws-regions/blob/main/LICENSE)
for details.
