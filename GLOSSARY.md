# Domain Glossary

> Inferred during codebase bootstrapping by `python-bootstrap-context`. All terms are marked `_(unconfirmed)_` until confirmed by a human via `python-grill-with-docs`.

## Partition _(unconfirmed)_
A distinct administrative and geopolitical grouping of AWS infrastructure. AWS partitions operate in isolation with dedicated credential domains. Standard partitions include `aws` (commercial worldwide), `aws-cn` (China), `aws-us-gov` (AWS GovCloud US), and `aws-eusc` (AWS European Sovereign Cloud).

## Region _(unconfirmed)_
A distinct physical and geographical location in the world where AWS clusters data centers, designated by a canonical identifier string (for example, `us-east-1` or `eu-central-1`). Not to be confused with an Availability Zone, which is a sub-division of a region and is out of scope for this library.
- **Avoid:** `zone`, `availability_zone`

## Endpoints Document _(unconfirmed)_
The machine-readable JSON data file published upstream by the `botocore` project containing the canonical map of partitions, regions, and service endpoints.

## Custom Region _(unconfirmed)_
A user-specified region identifier appended locally to a partition's region list via configuration, allowing consumers to register regions before they appear in upstream endpoints data or for private emulation.
- **Avoid:** `extra_region`, `added_region`

## Ignored Region _(unconfirmed)_
A user-specified region identifier configured to be excluded and filtered out from the final list of active regions for a given partition.
- **Avoid:** `excluded_region`, `blocked_region`, `skipped_region`

## Configuration File _(unconfirmed)_
A YAML document located by default at `~/.config/aws_regions.config` or provided as an override path, specifying customized region additions and exclusions per partition.

## Config _(unconfirmed)_
The in-memory, parsed form of a Configuration File (`aws_regions.config.Config`), holding a `PartitionConfig` with the Custom Regions and Ignored Regions of each configured partition. Partitions that are not configured yield empty lists. A Configuration File that cannot be used raises `ConfigError`.

## Partition Data _(unconfirmed)_
The subset of the upstream endpoints document describing a single partition, including its identifier, name, and registered regions dictionary.

## Region List _(unconfirmed)_
The aggregated and deduplicated set of region identifiers for one or all partitions, after adding custom regions and filtering out ignored regions.
