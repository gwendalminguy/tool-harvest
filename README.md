# Dig

A data acquisition and extraction tool designed to collect, archive, and structure information from multiple sources.

## Description

The project aims to provide a reusable and extensible framework for retrieving data from different content providers and media types. The initial focus is on collecting radio programme records from the [INA Catalogue](https://catalogue.ina.fr/), starting with *Le Masque et la Plume*, a broadcast from **France Inter**.

## Objectives

- Support multiple data sources through dedicated source integrations.
- Support different media types, starting with radio programmes.
- Discover and index available records from external sources.
- Download and archive raw source documents.
- Extract and normalize relevant information.
- Preserve source references and data provenance.
- Provide structured data that can be exported and consumed by other applications.

## Project Structure

The project contains several files and directories, which are the following:

| Files | Description |
| :---- | :---------- |
| `data/db/<SOURCE>.db` | The local database file for each source. |
| `data/.../<SOURCE>/<TYPE>/raw/<ID>.html` | The original raw HTML documents. |
| `data/.../<SOURCE>/<TYPE>/metadata/<ID>.json` | The JSON files with documents download metadata. |
| [`schemas/`](schemas/) | The SQL database schemas. |
| [`scripts/`](scripts/) | The acquisition and extraction scripts. |
| [`LICENSE`](LICENSE) | The text file defining the license of the tool. |
| [`requirements.txt`](requirements.txt) | The text file listing the dependencies of the tool. |

## Sources

The acquisition process is designed to support multiple sources.

**Initial sources**:

- [INA Catalogue](https://catalogue.ina.fr)

**Initial media type**:

- Radio Programmes

Additional sources and media types may be supported as the project evolves.

## Data Acquisition

The acquisition process is divided into distinct stages:

1. **Discovery**: search external sources and build an inventory of available records and their identifiers.
2. **Download**: retrieve individual records and archive their original content.
3. **Extraction**: extract relevant information from archived documents.
4. **Normalization**: transform extracted information into a consistent, structured format.

Raw documents are preserved independently from extracted data, allowing extraction rules to evolve without repeatedly querying external sources. All acquired data is stored locally in the `data/` directory.

## Installation

In order to install Dig, the two steps of this guide must be followed:

**1. Cloning the repository**

To use Dig, this repository must be cloned locally, using the following command:

```bash
git clone https://github.com/gwendalminguy/tool-dig.git
```

**2. Installing the dependencies**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Project Status

The initial development phase focuses on:

- Implementing INA radio programme discovery.
- Building a local inventory of source records.
- Downloading and archiving individual INA notices.
- Developing extraction and normalization mechanisms.
