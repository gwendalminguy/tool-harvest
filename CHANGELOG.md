# Changelog

This document tracks the history for notable changes to **Harvest**.

## [0.1.2] - 2026-12-02

Improves CLI reliability, error handling, and input validation.

### Added

- Validation of source-specific options against handler signatures
- Help messages for CLI arguments and options
- CLI tests for `discover` and `process` commands
- Contributing documentation

### Changed

- Centralized handler resolution with error handling
- Improved error handling for invalid sources and options
- Blocked unintended network connections during tests

## [0.1.1] - 2026-11-29

Fixes packaging issues identified after the initial release.

### Fixed

- Included missing JSON resource files in package distributions
- Updated licence declaration to use the SPDX standard

## [0.1.0] - 2026-11-29

Initial release of **Harvest**, a CLI tool to collect, archive, and structure information from multiple sources.

### Features

- **INA Catalogue** source integration ([French National Audiovisual Institute](https://inatheque.ina.fr))
- Extensible source registry to simplify future source integrations
- Command-line interface to interact with available sources
- Source-specific options to support additional parameters

### Commands

```bash
$ harvest discover <SOURCE> <QUERY>     [--option KEY=VALUE]
$ harvest process <SOURCE> <QUERY>      [--limit N]
```
