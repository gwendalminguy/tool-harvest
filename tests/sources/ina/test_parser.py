"""
tests/sources/ina/test_parser.py
INA parser tests.
"""
from harvest.sources.ina.parser import INAParser

from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"

@pytest.fixture
def notice_html():
    return (FIXTURES_DIR / "notice.html").read_text(encoding="utf-8")


class TestINAParser:
    """
    Tests for INAParser.
    """
    def test_parse(self, notice_html):
        result = INAParser().parse(notice_html)

        assert result == {
            "id": "PHD99212193",
            "title": "Cinéma",
            "collection": "Le masque et la plume",
            "channel": "France Inter",
            "broadcast_date": "04/01/1970",
            "broadcast_day": "dimanche",
            "recording_date": "03/01/1970",
            "broadcast_type": "Première diffusion",
            "start_time": "20:25:00",
            "end_time": "21:20:40",
            "duration": "00:55:40",
            "category": "Cinéma",
            "genres": "Magazine",
            "document_type": "Emission simple",
            "credits": "PRO,Polac Michel ; PRO,Bastide François Régis ; PRE,Polac Michel ; PRE,Bastide François Régis ; PAR,Rabaudy Nicolas de ; PAR,Marcabru Pierre ; PAR,Bory Jean Louis ; PAR,Charensol Georges ; PAR,Dobzynski Charles ; INT,Groupe d'Etudes et de Recherches Musicales",
            "description": "Les improvisations musicales sont interprétées par le GERM (groupe d'Etudes et de Réalisations Musicales)\nNicolas de RABAUDY, Pierre MARCABRU, Jean Louis BORY, Georges CHARENSOL, Michel CAPDENAC parlent de :\n- \"Détruire, dit-elle \", de Marguerite DURAS\n- \"Willie Boy\", d'Abraham POLONSKY\n- \"Fleur de cactus \", de Gene SAKS\n- \"Le Lion en hiver\", de Anthony Harvey\n- \"Satyricon \"de Federico FELLINI\n- \"Hello Dolly !\", de Gene KELLY",
            "organization": "ORTF",
            "production_nature": "01",
            "production": "Producteur, Paris : Office national de radiodiffusion télévision française, 1970",
            "geographic_scope": "National",
            "archive_collection": "Archives Radio Pro",
            "archive_fund": "INA",
        }

    def test_parse_empty_html(self):
        result = INAParser().parse("")

        assert result == {}
