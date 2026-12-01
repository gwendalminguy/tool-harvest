"""
tests/test_cli.py
CLI module tests.
"""
from typer.testing import CliRunner
from unittest.mock import AsyncMock, patch

from harvest.cli import app

import pytest

runner = CliRunner()


class TestDiscover:
    """
    Tests for discover.
    """
    @patch("harvest.cli.get_source_fn")
    def test_discover_success(self, mock_get_source_fn):
        mock_handler = AsyncMock()
        mock_get_source_fn.return_value = mock_handler

        result = runner.invoke(app, ["discover", "ina", "test"])

        assert result.exit_code == 0

        mock_get_source_fn.assert_called_once_with(
            source="ina",
            fn="discover",
        )

        mock_handler.assert_awaited_once_with(query="test")


    @patch("harvest.cli.get_source_fn")
    def test_discover_unknown_source(self, mock_get_source_fn):
        mock_get_source_fn.side_effect = ValueError("Unknown source: unknown")

        result = runner.invoke(app, ["discover", "unknown", "test"])

        assert result.exit_code != 0
        assert "Unknown source: unknown" in result.output

        mock_get_source_fn.assert_called_once_with(
            source="unknown",
            fn="discover",
        )


    @patch("harvest.cli.get_source_fn")
    @pytest.mark.parametrize(
        ("arguments, missing"),
        [
            (["discover"], "source"),
            (["discover", "ina"], "query"),
        ],
        ids=[
            "missing-source",
            "missing-query",
        ],
    )
    def test_discover_missing_arguments(self, mock_get_source_fn, arguments, missing):
        result = runner.invoke(app, arguments)

        assert result.exit_code != 0
        assert f"Missing argument '{missing}'" in result.output

        mock_get_source_fn.assert_not_called()


    @patch("harvest.cli.get_source_fn")
    def test_discover_options_valid(self, mock_get_source_fn):
        mock_handler = AsyncMock()
        mock_get_source_fn.return_value = mock_handler

        result = runner.invoke(
            app, 
            [
                "discover",
                "ina",
                "test",
                "--option",
                "media-type=RADIO",
                "--option",
                "media-name=France Inter",
            ],
        )

        assert result.exit_code == 0

        mock_get_source_fn.assert_called_once_with(
            source="ina",
            fn="discover",
        )

        mock_handler.assert_awaited_once_with(
            query="test",
            media_type="RADIO",
            media_name="France Inter",
        )


    @patch("harvest.cli.get_source_fn")
    def test_discover_options_invalid(self, mock_get_source_fn):
        async def mock_handler(query: str, media_type: str, media_name: str):
            pass

        mock_get_source_fn.return_value = mock_handler
        result = runner.invoke(
            app,
            [
                "discover",
                "ina",
                "test",
                "-o",
                "hello=world",
            ],
        )

        assert result.exit_code != 0
        assert "Unknown options: hello" in result.output


class TestProcess:
    """
    Tests for process.
    """
    @patch("harvest.cli.get_source_fn")
    def test_process_success(self, mock_get_source_fn):
        mock_handler = AsyncMock()
        mock_get_source_fn.return_value = mock_handler

        result = runner.invoke(app, ["process", "ina", "test"])

        assert result.exit_code == 0

        mock_get_source_fn.assert_called_once_with(
            source="ina",
            fn="process",
        )

        mock_handler.assert_awaited_once_with(
            query="test",
            limit=None,
        )


    @patch("harvest.cli.get_source_fn")
    def test_process_unknown_source(self, mock_get_source_fn):
        mock_get_source_fn.side_effect = ValueError("Unknown source: unknown")

        result = runner.invoke(app, ["process", "unknown", "test"])

        assert result.exit_code != 0
        assert "Unknown source: unknown" in result.output

        mock_get_source_fn.assert_called_once_with(
            source="unknown",
            fn="process",
        )


    @patch("harvest.cli.get_source_fn")
    @pytest.mark.parametrize(
        ("arguments, missing"),
        [
            (["process"], "source"),
            (["process", "ina"], "query"),
        ],
        ids=[
            "missing-source",
            "missing-query",
        ],
    )
    def test_process_missing_arguments(self, mock_get_source_fn, arguments, missing):
        result = runner.invoke(app, arguments)

        assert result.exit_code != 0
        assert f"Missing argument '{missing}'" in result.output

        mock_get_source_fn.assert_not_called()


    @patch("harvest.cli.get_source_fn")
    def test_process_with_limit(self, mock_get_source_fn):
        mock_handler = AsyncMock()
        mock_get_source_fn.return_value = mock_handler

        result = runner.invoke(
            app,
            [
                "process",
                "ina",
                "test",
                "--limit",
                "10",
            ],
        )

        assert result.exit_code == 0

        mock_get_source_fn.assert_called_once_with(
            source="ina",
            fn="process",
        )

        mock_handler.assert_awaited_once_with(
            query="test",
            limit=10,
        )
