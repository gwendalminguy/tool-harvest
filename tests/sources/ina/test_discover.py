"""
tests/sources/ina/test_discover.py
INA discover tests.
"""
from harvest.sources.ina.discover import (
    slugify,
    extract_notices, 
    search_source,
    save_discovery,
    discover,
)

from pathlib import Path
from unittest.mock import AsyncMock

import json
import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"

@pytest.fixture
def mock_client():
    return AsyncMock()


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


class TestExtractNotices:
    """
    Tests for extract_notices.
    """
    def test_extract_notices(self):
        html = (FIXTURES_DIR / "search_results.html").read_text(
            encoding="utf-8"
        )

        result = extract_notices(html)

        assert result == [
            {
                "id": "PH_PHD99212193",
                "url": "https://catalogue.ina.fr/doc/TV-RADIO/PH_PHD99212193/cinema?rang=1",
                "metadata": {
                    "rank": 1,
                    "media_name": "France Inter",
                    "broadcast_date": "1970-01-04",
                    "broadcast_time": "20:25:00",
                    "emission_title": "Le masque et la plume",
                    "program_title": "Cinéma",
                    "duration": "00:55:40",
                },
            },
            {
                "id": "PH_PHD99235391",
                "url": "https://catalogue.ina.fr/doc/TV-RADIO/PH_PHD99235391/cinema?rang=2",
                "metadata": {
                    "rank": 2,
                    "media_name": "France Inter",
                    "broadcast_date": "1980-01-06",
                    "broadcast_time": "00:00:00:00",
                    "emission_title": "Le masque et la plume",
                    "program_title": "Cinéma",
                    "duration": "01:02:08",
                },
            },
            {
                "id": "PH_00469554",
                "url": "https://catalogue.ina.fr/doc/TV-RADIO/PH_00469554/litterature-special-samuel-beckett?rang=3",
                "metadata": {
                    "rank": 3,
                    "media_name": "France Inter",
                    "broadcast_date": "1990-01-07",
                    "broadcast_time": "20:05:00",
                    "emission_title": "Le masque et la plume",
                    "program_title": "Littérature : spécial Samuel BECKETT",
                    "duration": "00:55:00",
                },
            },
            {
                "id": "RD_1096650.001",
                "url": "https://catalogue.ina.fr/doc/TV-RADIO/RD_1096650.001/le-masque-et-la-plume-du-02-janvier-2000?rang=4",
                "metadata": {
                    "rank": 4,
                    "media_name": "France Inter",
                    "broadcast_date": "2000-01-02",
                    "broadcast_time": "20:08:00",
                    "emission_title": "Le masque et la plume",
                    "program_title": "Le masque et la plume du 02 janvier 2000",
                    "duration": "00:52:00:00",
                },
            },
            {
                "id": "RD_4083962.001",
                "url": "https://catalogue.ina.fr/doc/TV-RADIO/RD_4083962.001/le-masque-et-la-plume-emission-du-03-janvier-2010?rang=5",
                "metadata": {
                    "rank": 5,
                    "media_name": "France Inter",
                    "broadcast_date": "2010-01-03",
                    "broadcast_time": "20:04:00",
                    "emission_title": "Le masque et la plume",
                    "program_title": "Le masque et la plume : émission du 03 janvier 2010",
                    "duration": "00:55:17:00",
                },
            },
        ]


class TestSearchSource:
    """
    Tests for search_source.
    """
    @pytest.mark.asyncio
    async def test_search_source_single_page(self, mock_client, mocker):
        mocker.patch(
            "harvest.sources.ina.discover.extract_notices",
            side_effect=[
                [{"id": "PH_123"}],
                [],
            ],
        )

        mock_client.search.side_effect = ["HTML page 1", ""]

        result = await search_source(
            client=mock_client,
            media_type="RADIO",
            media_name="France Inter",
            emission_title="le masque et la plume",
        )

        assert result == [{"id": "PH_123"}]
        assert mock_client.search.call_count == 2

        mock_client.search.assert_any_await(
            base_label="RADIO",
            emission_title="le masque et la plume",
            media_name="France Inter",
            page=1,
        )

        mock_client.search.assert_any_await(
            base_label="RADIO",
            emission_title="le masque et la plume",
            media_name="France Inter",
            page=2,
        )

    @pytest.mark.asyncio
    async def test_search_source_multiple_pages(self, mock_client, mocker):
        mocker.patch(
            "harvest.sources.ina.discover.extract_notices",
            side_effect=[
                [{"id": "PH_123"}, {"id": "PH_456"}],
                [{"id": "PH_456"}, {"id": "PH_789"}],
                [],
            ],
        )
        mock_client.search.side_effect = [
            "HTML page 1",
            "HTML page 2",
            "HTML page 3",
        ]

        mocker.patch("harvest.sources.ina.discover.asyncio.sleep")

        result = await search_source(
            client=mock_client,
            media_type="RADIO",
            media_name="France Inter",
            emission_title="le masque et la plume",
        )

        assert result == [
            {"id": "PH_123"},
            {"id": "PH_456"},
            {"id": "PH_789"},
        ]

        assert mock_client.search.call_count == 3

    @pytest.mark.asyncio
    async def test_search_source_empty_results(self, mock_client, mocker):
        mocker.patch(
            "harvest.sources.ina.discover.extract_notices",
            return_value=[],
        )
        mock_client.search.return_value = ""

        result = await search_source(
            client=mock_client,
            media_type="RADIO",
            media_name="France Inter",
            emission_title="le masque et la plume",
        )

        assert result == []
        assert mock_client.search.call_count == 1

    @pytest.mark.asyncio
    async def test_search_source_client_error(self, mock_client):
        mock_client.search.side_effect = RuntimeError("INA unavailable")

        with pytest.raises(RuntimeError, match="INA unavailable"):
            await search_source(
                client=mock_client,
                media_type="RADIO",
                media_name="France Inter",
                emission_title="le masque et la plume",
            )


class TestSaveDiscovery:
    """
    Tests for save_discovery.
    """
    def test_save_discovery_new_file(self, tmp_path):
        notices = [
            {"id": "PH_123"},
            {"id": "PH_456"},
        ]

        output_file = save_discovery(
            notices=notices,
            media_type="RADIO",
            media_name="France Inter",
            emission_title="le masque et la plume",
            data_dir=tmp_path,
        )

        assert output_file == (
            tmp_path / "le-masque-et-la-plume" / "discovery.json"
        )

        assert output_file.exists()

        discovery = json.loads(output_file.read_text(encoding="utf-8"))

        assert discovery == {
            "source": "ina",
            "media_type": "RADIO",
            "media_name": "France Inter",
            "emission_title": "le masque et la plume",
            "notices": notices,
        }

    def test_save_discovery_merge_notices(self, tmp_path):
        output_dir = tmp_path / "le-masque-et-la-plume"
        output_dir.mkdir(parents=True)

        output_file = output_dir / "discovery.json"

        existing_discovery = {
            "source": "ina",
            "media_type": "RADIO",
            "media_name": "France Inter",
            "emission_title": "le masque et la plume",
            "notices": [
                {"id": "PH_123"},
                {"id": "PH_456"},
            ],
        }

        output_file.write_text(
            json.dumps(existing_discovery),
            encoding="utf-8",
        )

        new_notices = [
            {"id": "PH_456"},
            {"id": "PH_789"},
        ]

        save_discovery(
            notices=new_notices,
            media_type="RADIO",
            media_name="France Inter",
            emission_title="le masque et la plume",
            data_dir=tmp_path,
        )

        discovery = json.loads(output_file.read_text(encoding="utf-8"))

        assert discovery["notices"] == [
            {"id": "PH_123"},
            {"id": "PH_456"},
            {"id": "PH_789"},
        ]

    def test_save_discovery_update_existing_notice(self, tmp_path):
        output_dir = tmp_path / "le-masque-et-la-plume"
        output_dir.mkdir(parents=True)

        output_file = output_dir / "discovery.json"

        existing_discovery = {
            "notices": [
                {"id": "PH_123", "title": "Ancien titre"},
            ],
        }

        output_file.write_text(
            json.dumps(existing_discovery),
            encoding="utf-8",
        )

        new_notices = [
            {"id": "PH_123", "title": "Nouveau titre"},
        ]

        save_discovery(
            notices=new_notices,
            media_type="RADIO",
            media_name="France Inter",
            emission_title="le masque et la plume",
            data_dir=tmp_path,
        )

        discovery = json.loads(output_file.read_text(encoding="utf-8"))

        assert discovery["notices"] == [
            {"id": "PH_123", "title": "Nouveau titre"},
        ]

    @pytest.mark.parametrize(
        "content",
        [
            [],
            {"notices": "string"},
            {"notices": None},
            {},
        ],
        ids=[
            "invalid-root",
            "notices-wrong-type",
            "notices-none",
            "notices-missing",
        ],
    )
    def test_save_discovery_invalid_structure(self, tmp_path, content):
        output_dir = tmp_path / "le-masque-et-la-plume"
        output_dir.mkdir(parents=True)

        output_file = output_dir / "discovery.json"
        output_file.write_text(json.dumps(content), encoding="utf-8")

        with pytest.raises(ValueError, match="Invalid"):
            save_discovery(
                notices=[],
                media_type="RADIO",
                media_name="France Inter",
                emission_title="le masque et la plume",
                data_dir=tmp_path,
            )

    def test_save_discovery_invalid_json(self, tmp_path):
        output_dir = tmp_path / "le-masque-et-la-plume"
        output_dir.mkdir(parents=True)

        output_file = output_dir / "discovery.json"
        output_file.write_text("{invalid json", encoding="utf-8")

        with pytest.raises(json.JSONDecodeError):
            save_discovery(
                notices=[],
                media_type="RADIO",
                media_name="France Inter",
                emission_title="le masque et la plume",
                data_dir=tmp_path,
            )


class TestDiscover:
    """
    Tests for discover.
    """
    @pytest.mark.asyncio
    async def test_discover(self, mocker):
        notices = [{"id": "123", "url": "https://example.com"}]
        output_file = Path("discovery.json")

        mock_search = mocker.patch(
            "harvest.sources.ina.discover.search_source",
            return_value=notices,
        )

        mock_save = mocker.patch(
            "harvest.sources.ina.discover.save_discovery",
            return_value=output_file,
        )

        mock_client = mocker.patch(
            "harvest.sources.ina.discover.INAClient"
        )

        mock_client.return_value.close = mocker.AsyncMock()

        await discover(
            media_type="RADIO",
            media_name="France Inter",
            emission_title="le masque et la plume",
        )

        mock_search.assert_awaited_once_with(
            client=mock_client.return_value,
            media_type="RADIO",
            media_name="France Inter",
            emission_title="le masque et la plume",
        )

        mock_save.assert_called_once_with(
            notices=notices,
            media_type="RADIO",
            media_name="France Inter",
            emission_title="le masque et la plume",
        )

        mock_client.return_value.close.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_discover_invalid_media_type(self):
        with pytest.raises(ValueError, match="Unsupported media type"):
            await discover(
                media_type="television",
                media_name="France Inter",
                emission_title="le masque et la plume",
            )


    @pytest.mark.asyncio
    async def test_discover_invalid_media_name(self):
        with pytest.raises(ValueError, match="Unsupported media name"):
            await discover(
                media_type="RADIO",
                media_name="hello world",
                emission_title="le masque et la plume",
            )
