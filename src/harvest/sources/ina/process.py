"""
harvest/sources/ina/process.py
Module containing INA process functions.
"""
from harvest.sources.ina.client import INAClient
from harvest.sources.ina.discover import slugify
from harvest.sources.ina.parser import INAParser
from harvest.utils import slugify

from pathlib import Path

import asyncio
import json

DATA_DIR = Path("data")


def get_pending_items(
    emission_title: str, 
    data_dir: Path = DATA_DIR,
    limit: int | None = None,
) -> list[dict]:
    """
    Find discovered notices that still require processing,
    by comparing discovery list with existing HTML and JSON files.
    """
    if limit is not None and limit < 0:
        raise ValueError(f"Invalid limit: {limit}")

    input_dir = data_dir / slugify(emission_title)
    input_file = input_dir / "discovery.json"

    if input_file.exists():
        with input_file.open("r", encoding="utf-8") as file:
            discovery = json.load(file)

        if not isinstance(discovery, dict):
            raise ValueError(f"Invalid discovery structure: {input_file}")

        if not isinstance(discovery.get("notices"), list):
            raise ValueError(f"Invalid notices list: {input_file}")

    else:
        raise FileNotFoundError(f"Discovery file not found: {input_file}")

    # Determine the processing status of each discovered notice.
    discovered_notices = [
        {
            "rank": notice["metadata"]["rank"],
            "id": notice["id"],
            "url": notice["url"],
            "fetched": (input_dir / "notices" / "raw" / f"{notice['id']}.html").is_file(),
            "extracted": (input_dir / "notices" / "extracted" / f"{notice['id']}.json").is_file(),
        }
        for notice in discovery["notices"]
        if isinstance(notice, dict) and notice.get("id")
    ]

    # Keep notices that still require at least one processing step.
    pending = [
        notice
        for notice in discovered_notices
        if not notice["fetched"] or not notice["extracted"]
    ]

    # Apply the limit after filtering already processed notices.
    if limit is not None:
        pending = pending[:limit]

    return pending


async def fetch_item(
    client: INAClient,
    url: str,
) -> str:
    """
    Fetch an INA notice page and return its raw HTML.
    """
    html = await client.fetch(url=url)

    return html


def save_raw(
    emission_title: str,
    item_id: str,
    html: str,
    data_dir: Path = DATA_DIR,
) -> Path:
    """
    Save raw HTML content to the emission's raw directory.
    """
    output_dir = data_dir / slugify(emission_title) / "notices" / "raw"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"{item_id}.html"
    output_file.write_text(html, encoding="utf-8")

    return output_file


def extract_item(
    emission_title: str,
    item_id: str,
    html: str,
    data_dir: Path = DATA_DIR,
) -> Path:
    """
    Extract structured data from an INA notice and save it as JSON.
    """
    parser = INAParser()
    data = parser.parse(html)

    output_dir = data_dir / slugify(emission_title) / "notices" / "extracted"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"{item_id}.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    return output_file


async def process(
    query: str,
    limit: int | None = None,
) -> None:
    emission_title = query

    items = get_pending_items(
        emission_title=emission_title,
        limit=limit,
    )

    client = INAClient()

    try:
        for item in items:
            html = await fetch_item(
                client=client,
                url=item["url"],
            )

            save_raw(
                emission_title=emission_title,
                item_id=item["id"],
                html=html,
            )

            extract_item(
                emission_title=emission_title,
                item_id=item["id"],
                html=html,
            )

            print(f"[INFO] Fetched and saved: {item['id']}")

            await asyncio.sleep(0.5)
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(process(
        emission_title="le masque et la plume",
        limit=10,
    ))
