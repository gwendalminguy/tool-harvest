"""
tests/test_utils.py
Utils module tests.
"""
from harvest.utils import slugify

import pytest


class TestSlugify:
    """
    Tests for slugify.
    """
    @pytest.mark.parametrize(
        "value, result",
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
