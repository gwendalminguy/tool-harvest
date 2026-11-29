"""
harvest/utils.py
Module containing utility functions.
"""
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
