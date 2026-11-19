"""
tests/sources/ina/test_process.py
INA process tests.
"""
from harvest.sources.ina.discover import slugify
from harvest.sources.ina.process import (
    get_pending_items,
    fetch_item,
    save_raw,
    extract_item,
    process,
)

from unittest.mock import AsyncMock

import json
import pytest

@pytest.fixture
def mock_client():
    return AsyncMock()

@pytest.fixture
def discovery(request, tmp_path):
    emission_title, notice_count = request.param

    output_dir = tmp_path / slugify(emission_title)
    output_dir.mkdir(parents=True)

    notices = [
        {
            "id": f"PH_{i:03}",
            "url": f"https://catalogue.ina.fr/doc/TV-RADIO/PH_{i:03}",
            "metadata": {"rank": i},
        }
        for i in range(1, notice_count + 1)
    ]

    (output_dir / "discovery.json").write_text(
        json.dumps({"notices": notices}),
        encoding="utf-8",
    )

    return {
        "emission_title": emission_title,
        "notices": notices,
        "output_dir": output_dir,
    }


class TestGetPendingItems:
    """
    Tests for get_pending_items.
    """
    @pytest.mark.parametrize(
        "discovery",
        [("le masque et la plume", 4)],
        ids=["le-masque-et-la-plume"],
        indirect=True,
    )
    def test_get_pending_items(self, tmp_path, discovery):
        raw_dir = discovery["output_dir"] / "notices" / "raw"
        extracted_dir = discovery["output_dir"] / "notices" / "extracted"

        raw_dir.mkdir(parents=True)
        extracted_dir.mkdir(parents=True)

        (raw_dir / "PH_002.html").touch()
        (extracted_dir / "PH_003.json").touch()

        (raw_dir / "PH_004.html").touch()
        (extracted_dir / "PH_004.json").touch()

        result = get_pending_items(
            emission_title=discovery["emission_title"],
            data_dir=tmp_path,
        )

        assert result == [
            {
                "rank": 1,
                "id": "PH_001",
                "url": "https://catalogue.ina.fr/doc/TV-RADIO/PH_001",
                "fetched": False,
                "extracted": False,
            },
            {
                "rank": 2,
                "id": "PH_002",
                "url": "https://catalogue.ina.fr/doc/TV-RADIO/PH_002",
                "fetched": True,
                "extracted": False,
            },
            {
                "rank": 3,
                "id": "PH_003",
                "url": "https://catalogue.ina.fr/doc/TV-RADIO/PH_003",
                "fetched": False,
                "extracted": True,
            },
        ]

    @pytest.mark.parametrize(
        "discovery",
        [("le masque et la plume", 4)],
        ids=["le-masque-et-la-plume"],
        indirect=True,
    )
    def test_get_pending_items_limit(self, tmp_path, discovery):
        result = get_pending_items(
            emission_title=discovery["emission_title"],
            data_dir=tmp_path,
            limit=2,
        )

        assert [item["id"] for item in result] == [
            "PH_001",
            "PH_002",
        ]

    def test_get_pending_items_invalid_limit(self, tmp_path):
        with pytest.raises(ValueError, match="Invalid limit"):
            get_pending_items(
                emission_title="le masque et la plume",
                data_dir=tmp_path,
                limit=-1,
            )

    def test_get_pending_items_missing_file(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            get_pending_items(
                emission_title="le masque et la plume",
                data_dir=tmp_path,
            )


class TestFetchItem:
    """
    Tests for fetch_item.
    """
    @pytest.mark.asyncio
    async def test_fetch_item(self, mock_client):
        mock_client.fetch.return_value = "<html>INA Notice</html>"

        result = await fetch_item(
            client=mock_client,
            url="https://catalogue.ina.fr/doc/TV-RADIO/PH_123",
        )

        assert result == "<html>INA Notice</html>"

        mock_client.fetch.assert_awaited_once_with(
            url="https://catalogue.ina.fr/doc/TV-RADIO/PH_123",
        )


class TestSaveRaw:
    """
    Tests for save_raw.
    """
    def test_save_raw(self, tmp_path):
        html = "<html><body>INA Notice</body></html>"

        result = save_raw(
            item_id="PH_123",
            html=html,
            emission_title="le masque et la plume",
            data_dir=tmp_path,
        )

        expected_file = (
            tmp_path
            / "le-masque-et-la-plume"
            / "notices"
            / "raw"
            / "PH_123.html"
        )

        assert result == expected_file
        assert result.is_file()
        assert result.read_text(encoding="utf-8") == html


class TestExtractItem:
    """
    Tests for extract_item.
    """
    def test_extract_item(self, tmp_path, mocker):
        html = "<html><body>INA Notice</body></html>"

        parsed_data = {
            "title": "Le masque et la plume",
            "description": "Une émission de radio",
        }

        mock_parser = mocker.patch(
            "harvest.sources.ina.process.INAParser"
        )

        mock_parser.return_value.parse.return_value = parsed_data

        result = extract_item(
            item_id="PH_123",
            html=html,
            emission_title="le masque et la plume",
            data_dir=tmp_path,
        )

        expected_file = (
            tmp_path
            / "le-masque-et-la-plume"
            / "notices"
            / "extracted"
            / "PH_123.json"
        )

        assert result == expected_file
        assert result.is_file()

        saved_data = json.loads(result.read_text(encoding="utf-8"))

        assert saved_data == parsed_data

        mock_parser.return_value.parse.assert_called_once_with(html)


class TestProcess:
    """
    Tests for process.
    """
    @pytest.mark.asyncio
    async def test_process(self, mocker):
        items = [
            {"id": "123", "url": "https://example.com/123"},
            {"id": "456", "url": "https://example.com/456"},
        ]

        mock_get_pending = mocker.patch(
            "harvest.sources.ina.process.get_pending_items",
            return_value=items,
        )

        mock_fetch = mocker.patch(
            "harvest.sources.ina.process.fetch_item",
            return_value="<html></html>",
        )

        mock_save = mocker.patch(
            "harvest.sources.ina.process.save_raw",
        )

        mock_extract = mocker.patch(
            "harvest.sources.ina.process.extract_item",
        )

        mock_sleep = mocker.patch(
            "harvest.sources.ina.process.asyncio.sleep",
        )

        mock_client = mocker.patch(
            "harvest.sources.ina.process.INAClient"
        )

        mock_client.return_value.close = mocker.AsyncMock()

        await process(emission_title="le masque et la plume")

        mock_get_pending.assert_called_once_with(
            emission_title="le masque et la plume",
            limit=None,
        )

        assert mock_fetch.await_count == 2
        assert mock_save.call_count == 2
        assert mock_extract.call_count == 2
        assert mock_sleep.await_count == 2

        mock_client.return_value.close.assert_awaited_once()
