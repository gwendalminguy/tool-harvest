"""
harvest/sources/ina/client.py
Module containing INA client.
"""
import httpx


class INAClient:
    """
    Simple INA Client.
    """
    BASE_URL = "https://catalogue.ina.fr/docListe/TV-RADIO"
    USER_AGENT = "Harvest/0.1.0"

    def __init__(self):
        self.client = httpx.AsyncClient(
            headers={"User-Agent": self.USER_AGENT},
            timeout=10,
        )

    async def _request(
        self,
        url: str,
        *,
        params: dict | None = None,
    ) -> str:
        """
        Execute an HTTP GET request and handle potential errors.
        """
        try:
            response = await self.client.get(url, params=params)
            response.raise_for_status()
        except httpx.HTTPStatusError as e:
            raise RuntimeError(
                f"INA returned HTTP {e.response.status_code}: {url}"
            ) from e
        except httpx.RequestError as e:
            raise RuntimeError(f"Failed to reach INA: {url}") from e

        return response.text

    async def close(self):
        await self.client.aclose()

    async def search(
        self,
        *,
        base_label: str,
        emission_title: str,
        media_name: str,
        page: int = 1,
    ) -> str:
        """
        Search for INA notices.
        """
        params = {
            "base_label": base_label,
            "itousti_exact": emission_title,
            "sujets_filter": "Sujet",
            "ch": media_name,
            "bool_operator": "AND",
            "tri": "datdif0",
            "nbLignes": "500",
            "page": page,
        }

        return await self._request(self.BASE_URL, params=params)

    async def fetch(self, url: str) -> str:
        """
        Fetch an INA notice page.
        """
        return await self._request(url)
