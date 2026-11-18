# Harvest

A data acquisition and extraction tool designed to collect, archive, and structure information from multiple sources.

## Description

The project aims to provide a reusable and extensible framework for retrieving data from different content providers and media types. The initial focus is on collecting radio programme records from the [INA Catalogue](https://catalogue.ina.fr/).

## Objectives

- Support multiple data sources through dedicated source integrations.
- Support different media types, starting with radio programmes.
- Discover and index available records from external sources.
- Download and archive raw source documents.
- Extract and normalize relevant information.
- Preserve source references and data provenance.
- Provide structured data that can be exported and consumed by other applications.

## Flow Logic

On launch, Harvest works as follow:

1. **Selection**: select a data source, a media type, a media name, and a title to search for.
2. **Discovery**: query the source catalogue to discover available records and their notice identifier.
3. **Process**: retrieve notices individually and archive their original content as HTML files.
4. **Extraction**: extract relevant information from the archived documents as JSON files.
5. **Export**: produce structured records that can be consumed by other applications.

## Project Structure

The project contains several files and directories, which are the following:

| Files | Description |
| :---- | :---------- |
| [`src/`](src/) | The package source code directory. |
| [`tests/`](tests/) | The package tests directory. |
| [`CHANGELOG.md`](CHANGELOG.md) | The markdown file listing the changes history of the tool. |
| [`LICENSE`](LICENSE) | The text file defining the license of the tool. |
| [`README.md`](README.md) | The markdown file introducting the tool. |
| [`pyproject.toml`](pyproject.toml) | The packaging configuration file. |

## Output Format

```
data/
└── <TITLE>/
    ├── discovery.json
    └── notices/
        ├── raw/
        │   └── <ID>.html
        └── extracted/
            └── <ID>.json
```

## Sources

The acquisition process is designed to support multiple sources.

**Available Sources**:

- [INA Catalogue](https://catalogue.ina.fr)

Additional sources may be supported as the project evolves.

## Data Acquisition

The acquisition process is divided into two distinct stages:

1. **Discover**: search external sources and build a detailed inventory of available records with their identifiers.
2. **Process**: retrieve individual records, archive their original content as HTML files and extract structured information as JSON files.

Raw documents are preserved independently from extracted data, allowing extraction rules to evolve without repeatedly querying external sources. All acquired data is stored locally in a `data/` directory.

## Installation

In order to install Harvest, the two steps of this guide must be followed:

**1. Cloning the repository**

To use Harvest, this repository must be cloned locally, using the following command:

```bash
git clone https://github.com/gwendalminguy/tool-harvest.git
```

**2. Installing the dependencies**

```bash
python3 -m venv venv
source venv/bin/activate
pip install tool-harvest
```

## Project Status

The initial development phase focuses on:

- Implementing INA radio programme discovery.
- Building a local inventory of source records.
- Downloading and archiving individual INA notices.
- Developing extraction and normalization mechanisms.
