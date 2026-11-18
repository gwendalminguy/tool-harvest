"""
harvest/sources/ina/validation.py
Module containing INA validation functions.
"""
from pathlib import Path

import json

RESOURCES_DIR = Path(__file__).parent / "resources"


def load_json(filename: str) -> list[str]:
    path = RESOURCES_DIR / filename

    with path.open(encoding="utf-8") as file:
        return json.load(file)


MEDIA_TYPES = load_json("media_types.json")
MEDIA_NAMES = load_json("media_names.json")


def validate_media_type(media_type: str) -> None:
    if media_type not in MEDIA_TYPES:
        raise ValueError(f"Unsupported media type: {media_type}")


def validate_media_name(media_name: str) -> None:
    if media_name not in MEDIA_NAMES:
        raise ValueError(f"Unsupported media name: {media_name}")
