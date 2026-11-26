"""
harvest/sources/registry.py
Module containing sources registry.
"""
from harvest.sources import ina

from typing import Callable

SOURCES = {
    "ina": {
        "discover": ina.discover.discover,
        "process": ina.process.process,
    },
}


def get_source(source: str) -> Callable:
    """
    ...
    """
    try:
        return SOURCES[source]
    except KeyError:
        raise ValueError(f"Unknown source: {source}")
