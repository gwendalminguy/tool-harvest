"""
tests/test_utils.py
Utils module tests.
"""
from harvest.utils import slugify, parse_options, validate_options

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


class TestValidateOptions:
    """
    Tests for validate_options.
    """
    def test_options_valid(self):
        """
        Accepts options matching the handler signature.
        """
        def handler(query, media_type: str = None, media_name: str = None):
            pass

        validate_options(
            handler=handler,
            options={
                "media_type": "RADIO",
                "media_name": "France Inter",
            },
        )


    def test_options_unknown(self):
        """
        Raises ValueError when an option is not supported.
        """
        def handler(query, media_type: str = None):
            pass

        with pytest.raises(ValueError, match="Unknown options"):
            validate_options(
                handler=handler,
                options={"unknown": "value"},
            )


    def test_options_unknown_multiple(self):
        """
        Raises ValueError when multiple options are unsupported.
        """
        def handler(query, media_type: str = None):
            pass

        with pytest.raises(ValueError, match="Unknown options"):
            validate_options(
                handler=handler,
                options={
                    "abc": "def",
                    "foo": "bar",
                },
            )


    def test_options_empty(self):
        """
        Accepts an empty options dictionary.
        """
        def handler(query, media_type: str = None):
            pass

        validate_options(
            handler=handler,
            options={},
        )


    def test_options_kwargs(self):
        """
        Accepts arbitrary options when the handler has **kwargs.
        """
        def handler(query, **kwargs):
            pass

        validate_options(
            handler=handler,
            options={
                "media_type": "RADIO",
                "media_name": "France Inter",
            },
        )
