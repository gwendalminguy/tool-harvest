"""
harvest/utils.py
Module containing utility functions.
"""
from inspect import signature
from typing import Callable

import re
import typer
import unicodedata


def slugify(value: str) -> str:
    """
    Convert a string into a filesystem-friendly directory name.
    """
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii")
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)

    return value.strip("-")


def parse_options(options: list[str]) -> dict[str, str]:
    """
    Parse a list of options.
    """
    parsed = {}

    for option in options:
        key, separator, value = option.partition("=")

        if not separator or not key:
            raise typer.BadParameter(
                f'Invalid option "{option}". Expected: "KEY=VALUE"'
            )

        parsed[key.replace("-", "_")] = value

    return parsed


def validate_options(handler: Callable, options: dict) -> None:
    """
    Validate options against a handler's signature.
    """
    parameters = signature(handler).parameters

    unknown_options = options.keys() - parameters.keys()

    if unknown_options:
        raise ValueError(
            f"Unknown options: {', '.join(unknown_options)}"
        )
