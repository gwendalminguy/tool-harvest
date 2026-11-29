"""
tests/test_utils.py
Utils module tests.
"""
from harvest.utils import slugify, parse_options

import pytest
import typer


class TestSlugify:
    """
    Tests for slugify.
    """
    @pytest.mark.parametrize(
        ("value, result"),
        [
            ("Le Masque et la Plume", "le-masque-et-la-plume"),
            ("La Terre au carré", "la-terre-au-carre"),
            ("Les Pieds sur terre", "les-pieds-sur-terre"),
            ("L'été indien", "l-ete-indien"),
            ("France Culture   -   Les matins", "france-culture-les-matins"),
            ("Already-normalized", "already-normalized"),
        ],
        ids=[
            "standard-title",
            "title-with-accent",
            "title-with-spaces",
            "title-with-apostrophe",
            "title-with-special-characters",
            "title-already-normalized",
        ],
    )
    def test_slugify(self, value, result):
        assert slugify(value) == result


class TestParseOptions:
    """
    Tests for parse_options.
    """
    @pytest.mark.parametrize(
        ("options", "result"),
        [
            (
                ["media-type=VALUE"],
                {"media_type": "VALUE"},
            ),
            (
                ["media-type=VALUE", "media-name=Value"],
                {"media_type": "VALUE", "media_name": "Value"},
            ),
            (
                ["media-type="],
                {"media_type": ""},
            ),
        ],
        ids=[
            "option-single",
            "option-multiple",
            "option-missing-value",
        ],
    )
    def test_parse_options(self, options, result):
        assert parse_options(options) == result


    @pytest.mark.parametrize(
        "options",
        [
            ["media-type"],
            ["=VALUE"],
        ],
            ids=[
                "option-key-only",
                "option-missing-key",
            ],
    )
    def test_parse_options_invalid(self, options):
        with pytest.raises(typer.BadParameter):
            parse_options(options)


    def test_parse_options_emty(self):
        assert parse_options([]) == {}
