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


def get_source_fn(source: str, fn: str) -> Callable:
    """
    Get a function from a given source.
    """
    try:
        return SOURCES[source].get(fn)
    except KeyError:
        raise ValueError(f"Unknown source: {source}")
