"""
tests/sources/ina/test_client.py
INA client tests.
"""
from harvest.sources.ina.client import INAClient

import httpx
import pytest
import pytest_asyncio
import respx

@pytest_asyncio.fixture
async def ina_client():
    client = INAClient()

    yield client

    if not client.client.is_closed:
        await client.close()


class TestINAClient:
    """
    Tests for INA client.
    """
    @pytest.mark.asyncio
    @respx.mock
    async def test_search(self, ina_client):
        html = "<html><body>results</body></html>"

        route = respx.get(INAClient.BASE_URL).mock(
            return_value=httpx.Response(200, text=html)
        )

        result = await ina_client.search(
            base_label="RADIO",
            emission_title="Le masque et la plume",
            media_name="France Inter",
            page=3,
        )

        assert result == html
        assert route.called

        request = route.calls.last.request

        assert request.headers["User-Agent"] == "Harvest/0.1.0"

        assert dict(request.url.params) == {
            "base_label": "RADIO",
            "itousti_exact": "Le masque et la plume",
            "sujets_filter": "Sujet",
            "ch": "France Inter",
            "bool_operator": "AND",
            "tri": "datdif0",
            "nbLignes": "500",
            "page": "3",
        }

    @pytest.mark.asyncio
    @respx.mock
    async def test_fetch(self, ina_client):
        html = "<html><body>notice</body></html>"
        url = "https://catalogue.ina.fr/doc/TV-RADIO/RD_123"

        route = respx.get(url).mock(
            return_value=httpx.Response(200, text=html)
        )

        result = await ina_client.fetch(url)

        assert result == html
        assert route.called

        request = route.calls.last.request

        assert request.headers["User-Agent"] == "Harvest/0.1.0"
        assert str(request.url) == url

    @pytest.mark.asyncio
    @respx.mock
    async def test_search_http_error(self, ina_client):
        respx.get(INAClient.BASE_URL).mock(
            return_value=httpx.Response(500)
        )

        with pytest.raises(RuntimeError, match="HTTP 500"):
            await ina_client.search(
                base_label="RADIO",
                emission_title="Le masque et la plume",
                media_name="France Inter",
            )

    @pytest.mark.asyncio
    @respx.mock
    async def test_search_request_error(self, ina_client):
        respx.get(INAClient.BASE_URL).mock(
            side_effect=httpx.ConnectError("Connection refused")
        )

        with pytest.raises(RuntimeError, match="Failed to reach INA"):
            await ina_client.search(
                base_label="RADIO",
                emission_title="Le masque et la plume",
                media_name="France Inter",
            )

    @pytest.mark.asyncio
    @respx.mock
    async def test_fetch_http_error(self, ina_client):
        url = "https://catalogue.ina.fr/doc/TV-RADIO/RD_123"

        respx.get(url).mock(
            return_value=httpx.Response(404)
        )

        with pytest.raises(RuntimeError, match="HTTP 404"):
            await ina_client.fetch(url)

    @pytest.mark.asyncio
    @respx.mock
    async def test_fetch_request_error(self, ina_client):
        url = "https://catalogue.ina.fr/doc/TV-RADIO/RD_123"

        respx.get(url).mock(
            side_effect=httpx.ConnectError("Connection refused")
        )

        with pytest.raises(RuntimeError, match="Failed to reach INA"):
            await ina_client.fetch(url)

    @pytest.mark.asyncio
    async def test_close(self, ina_client):
        await ina_client.close()

        assert ina_client.client.is_closed
