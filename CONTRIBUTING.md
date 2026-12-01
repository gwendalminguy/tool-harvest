# Contributing

This document describes the development workflow, coding conventions, and release process for contributing to **Harvest**. Welcome, and thank you for your interest in contributing!

## Summary

- [1. Set Up](#1-set-up)
    - [Prerequisites](#prerequisites)
    - [Installation](#installation)
- [2. Development Workflow](#2-development-workflow)
    - [Branch Naming](#branch-naming)
    - [Feature Integration](#feature-integration)
    - [Release Process](#release-process)
- [3. Testing](#3-testing)
    - [Writing Tests](#writing-tests)
    - [Running Tests](#running-tests)
- [4. Pull Requests](#4-pull-requests)
    - [Target Branch](#target-branch)
    - [Title](#title)
    - [Description](#description)

## 1. Set Up

This section explains how to set up a development instance of **Harvest**.

### Prerequisites

In order to set up **Harvest**, the following prerequisites must be installed:

- [Python](https://www.python.org)
- [Git](https://git-scm.com)

### Installation

To get started, clone the repository and execute these commands:

```bash
$ git clone git@github.com:gwendalminguy/toolharvest.git
$ cd tool-harvest/
$ python3 -m venv venv
$ source venv/bin/activate
$ pip install -e ".[dev]"
```

That's it. You're all set!

## 2. Development Workflow

This section describes the development workflow to implement changes, new features and fixes in **Harvest**.

### Branch Naming

All modifications and implementations should be developed on a dedicated branch, created from the `dev` branch. Branch names should be short, descriptive, and reflect the purpose of the changes.

#### **Examples**:

- `feature/registry`
- `documentation/update`
- `fix/cli`

### Feature Integration

Working and integrating changes should follow this workflow:

1. Create a branch from `dev`.
2. Implement the feature, change, or fix.
3. Write or update the corresponding tests.
4. Run the test suite on the branch.
5. Open a pull request targeting `dev`.

Please create the pull request to integrate the changes by following the dedicated template in the [Pull Requests](#4-pull-requests) section.

Most pull requests should normally target the `dev` branch. Any pull request targeting the `main` branch should be reserved for a new release, by gathering one or more changes for a new version of **Harvest**. See the [Release Process](#release-process) section below for more information.

### Release Process

This workflow is intended for the project maintainer only.

1. Update `pyproject.toml`, `README.md` and `CHANGELOG.md` on `documentation/update`.
2. Open a pull request for `documentation/update` targeting `dev`.
3. Review and validate the pull request (**squash and merge**).
4. Run the test suite on `dev`.
5. Open a pull request for `dev` targeting `main`.
6. Review and validate the pull request (**merge commit**).
7. Switch to `main` and pull.
8. Create a tag:
    * `git tag -a vX.Y.Z -m "Tag Message"`
    * `git push origin vX.Y.Z`
9. Create a GitHub release:
    * Tag should be the one newly created
    * Title should be `Harvest vX.Y.Z - "Tag Message Adapted"`
    * Description should be the same as the `CHANGELOG.md` content
10. Switch to `dev`, merge `main` and push.
11. Clean the environment.
    * `rm -rf venv/ dist/ build/ *.egg-info`
12. Set up a new clean environment.
    * `python3 -m venv venv`
    * `source venv/bin/activate`
    * `pip install --upgrade pip build twine`
13. Rebuild and validate the package.
    * `python3 -m build`
    * `python -m twine check dist/*`
14. Publish the new package version to PyPI.
    * `python3 -m twine upload dist/*`

## 3. Testing

This section explains how and when to write and run tests for **Harvest**.

### Writing Tests

All tests are located in the `tests/` directory, and organized in subdirectories as follows:

- **`tests/`**: tests covering the core package functionality and the CLI.
- **`tests/sources/<SOURCE>/`**: tests covering a specific source integration.
- **`tests/sources/<SOURCE>/fixtures/`**: fixtures related to a specific source.

For every new feature implemented, appropriate tests should be written. Whenever possible, write tests that verify the expected behavior rather than the implementation details.

### Running Tests

**Pytest** is configured to block network connections that are not required by the tests. This ensures that tests cannot accidentally rely on external network services such as a source. Tests can be run using the following command:

```bash
$ pytest [ARGUMENTS]
```

All arguments are passed on to **Pytest**, so flags such as `-q` (*quiet*) and `-v` (*verbose*) can be used, as well as the path of a file or directory. Please run the full test suite before opening a pull request.

#### **Examples**:

```bash
$ pytest                            # Run all tests.
$ pytest -q                         # Run all tests in quiet mode.
$ pytest -v                         # Run all tests in verbose mode.
$ pytest tests/sources/             # Run all tests of a directory.
$ pytest tests/test_cli.py          # Run all tests of a file.
```

## 4. Pull Requests

This section describes the conventions used when opening a pull request.

### Target Branch

Unless preparing a new release, all pull requests should target the `dev` branch.

### Title

Pull request titles should briefly describe the purpose of the changes.

#### **Examples**:

- Implementation of Loading Progress Indicator
- Creation of INA Discover Module
- Documentation Update

### Description

Each pull request should include a short summary of its purpose, followed by the main changes introduced. Opening a pull request will automatically load the dedicated template. Please remove any section that do not apply.

#### **Example**:

```markdown
## Summary

This PR introduces the Follow Artist system, allowing authenticated users to follow and unfollow artists.

### Added

- CLI `discover` command
- CLI `process` command
- Test coverage

### Changed

- ...
```

**Welcome on board!**
