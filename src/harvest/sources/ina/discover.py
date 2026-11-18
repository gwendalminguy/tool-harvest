"""
harvest/sources/ina/discover.py
Module containing INA discovery functions.
"""
from harvest.sources.ina.client import INAClient

from bs4 import BeautifulSoup
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import asyncio
import json
import unicodedata
import re

MEDIA_TYPES = {
    "radio": "RADIO",
    "tv_nationale": "TVNAT",
    "tv_regionale": "TVREG",
    "tv_satellite": "TVSAT",
    "tv_publicite": "PUBTV",
}

DATA_DIR = Path("data")


async def search_source(
    client: INAClient,
    media_type: str,
    media_name: str,
    emission_title: str,
) -> list[dict]:
    """
    Search the INA catalogue and return discovered notices.
    """
    base_label = MEDIA_TYPES.get(media_type)

    if base_label is None:
        raise ValueError(f"Media type not available: {media_type}")

    page = 1
    notices = {}

    while True:
        html = await client.search(
            base_label=base_label,
            emission_title=emission_title,
            media_name=media_name,
            page=page,
        )

        page_notices = extract_notices(html)

        if not page_notices:
            break

        for notice in page_notices:
            notices[notice["id"]] = notice

        page += 1

        await asyncio.sleep(0.5)

    return list(notices.values())


def extract_notices(html: str) -> list[dict]:
    """
    Extract notice information from INA search results.
    """
    soup = BeautifulSoup(html, "html.parser")

    rows = soup.select(
        "#search-content-full-100-ss-titre "
        ".search-resultset tr:has(a[href*='/doc/TV-RADIO/'])"
    )

    notices = []

    for row in rows:
        cells = row.find_all("td", recursive=False)

        if len(cells) < 9:
            continue

        link = cells[5].find("a", href=True)

        if link is None:
            continue

        url = link["href"]
        notice_id = _extract_notice_id(url)

        if notice_id is None:
            continue

        try:
            broadcast_date = datetime.strptime(
                cells[2].get_text(strip=True),
                "%d/%m/%Y",
            ).date().isoformat()
        except ValueError:
            broadcast_date = None

        notices.append({
            "id": notice_id,
            "url": url,
            "metadata": {
                "rank": int(cells[0].get_text(strip=True)),
                "media_name": cells[1].get_text(strip=True),
                "broadcast_date": broadcast_date,
                "broadcast_time": cells[3].get_text(strip=True),
                "emission_title": cells[6].get_text(strip=True),
                "program_title": link.get_text(strip=True),
                "duration": cells[4].get_text(strip=True),
            },
        })

    return notices


def _extract_notice_id(url: str) -> str | None:
    """
    Extract an INA notice identifier from its URL.
    """
    path = urlparse(url).path
    match = re.search(r"/doc/TV-RADIO/([^/]+)", path)

    return match.group(1) if match else None


def slugify(value: str) -> str:
    """
    Convert a string into a filesystem-friendly directory name.
    """
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii")
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)

    return value.strip("-")


def save_discovery(
    notices: list[dict],
    media_type: str,
    media_name: str,
    emission_title: str,
    data_dir: Path = DATA_DIR,
) -> Path:
    """
    Save discovered notices to a JSON file.
    """
    output_dir = data_dir / slugify(emission_title)
    output_file = output_dir / "discovery.json"

    output_dir.mkdir(parents=True, exist_ok=True)

    if output_file.exists():
        with output_file.open("r", encoding="utf-8") as file:
            discovery = json.load(file)

        if not isinstance(discovery, dict):
            raise ValueError(f"Invalid discovery structure: {output_file}")

        if not isinstance(discovery.get("notices"), list):
            raise ValueError(f"Invalid notices list: {output_file}")

    else:
        discovery = {
            "source": "ina",
            "media_type": media_type,
            "media_name": media_name,
            "emission_title": emission_title,
            "notices": [],
        }

    # Index existing notices by ID.
    existing_notices = {
        notice["id"]: notice
        for notice in discovery["notices"]
        if isinstance(notice, dict) and notice.get("id")
    }

    # Merge new discoveries.
    for notice in notices:
        existing_notices[notice["id"]] = notice

    discovery.update({
        "source": "ina",
        "media_type": media_type,
        "media_name": media_name,
        "emission_title": emission_title,
        "notices": list(existing_notices.values()),
    })

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            discovery,
            file,
            ensure_ascii=False,
            indent=4,
        )

        file.write("\n")

    return output_file


async def discover(
    media_type: str,
    media_name: str,
    emission_title: str,
):
    client = INAClient()

    notices = await search_source(
        client=client,
        media_type=media_type,
        media_name=media_name,
        emission_title=emission_title,
    )

    output_file = save_discovery(
        notices=notices,
        media_type=media_type,
        media_name=media_name,
        emission_title=emission_title,
    )

    print(f"[INFO] Discovered: {len(notices)} notices")
    print(f"[INFO] Saved to: {output_file}")


if __name__ == "__main__":
    asyncio.run(discover(
        media_type="radio",
        media_name="France Inter",
        emission_title="le masque et la plume",
    ))
