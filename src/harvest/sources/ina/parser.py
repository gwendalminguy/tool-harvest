"""
harvest/sources/ina/parser.py
Module containing INA parser.
"""
from bs4 import BeautifulSoup


class INAParser:
    """
    Parse HTML pages from the INA catalogue.
    """
    FIELD_MAPPING = {
        "NO": "id",
        "TI": "title",
        "TICOL": "collection",
        "CH": "channel",
        "DATDIF": "broadcast_date",
        "JOUR": "broadcast_day",
        "DATENG": "recording_date",
        "STADIF": "broadcast_type",
        "HEURE": "start_time",
        "HEUREFIN": "end_time",
        "DUREE": "duration",
        "THEMAT": "category",
        "GENRE": "genres",
        "TYPDESCR": "document_type",
        "GEN": "credits",
        "RES": "description",
        "SP": "organization",
        "NATPRO": "production_nature",
        "PROD": "production",
        "GEO": "geographic_scope",
        "BASE": "archive_collection",
        "FONDS": "archive_fund",
    }

    def parse(self, html: str) -> dict:
        """
        Extract structured data from an INA notice page.
        """
        soup = BeautifulSoup(html, "html.parser")

        metadata = {}

        for cell in soup.select("td[id]"):
            field = self.FIELD_MAPPING.get(cell["id"])

            if field:
                metadata[field] = cell.get_text(
                    separator="\n",
                    strip=True,
                )

        return metadata
