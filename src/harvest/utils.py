"""
harvest/utils.py
Module containing utility functions.
"""
import re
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
