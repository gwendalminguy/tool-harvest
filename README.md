# Harvest

<div align="center">
    <a href="https://pypi.org/project/tool-harvest">
        <img src="https://img.shields.io/pypi/v/tool-harvest?color=blue">
    </a>
</div>

A data acquisition and extraction tool designed to collect, archive, and structure information from multiple sources.

## Description

The project aims to provide a reusable and extensible framework for retrieving structured data from different content providers of any media type, that can be consumed by other applications.

## Status

**v0.1.2** - Quality & Reliability Improvement \
Includes expanded test coverage, argument validation and error handling.

## Objectives

- Discover and index available records from external sources.
- Download and archive raw source documents and extract relevant information.
- Provide structured data that can be exported and consumed by other applications.
- Support multiple data sources through dedicated source integrations.
- Preserve source references and data provenance.

## Flow Logic

Harvest works as follow:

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
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | The markdown file describing contribution guidelines. |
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

It is recommended to create a virtual environment before installing Harvest:

```bash
$ python3 -m venv venv
$ source venv/bin/activate
$ pip install tool-harvest
```

## Usage

Harvest can be run using the following commands:

### Discover

```bash
$ harvest discover <source> <query> [<options>]         # Run Harvest to discover available records for a specified external source.
```

### Process

```bash
$ harvest process <source> <query> [<limit>]            # Run Harvest to process each record by downloading it and extracting relevant information.
```

### Help

```bash
$ harvest --help                                        # Show help with description for available commands.
$ harvest <command> --help                              # Show help with arguments/options description for the specified command.
```
