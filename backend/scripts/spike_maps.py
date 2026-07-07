"""
One-shot Serper Maps spike — run a single live search and print rankings.

Usage (from repo root):
  ..\\.venv\\Scripts\\python backend/scripts/spike_maps.py

Requires SERPER_API_KEY in .env (repo root). Uses 1 Serper credit.
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

# Repo root .env (searchgap-ai/.env)
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT / "backend") not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT / "backend"))


async def main() -> None:
    from dotenv import load_dotenv

    from app.providers.serper import SerperMapsProvider

    load_dotenv(_REPO_ROOT / ".env")

    api_key = os.environ.get("SERPER_API_KEY", "").strip()
    if not api_key:
        print("Error: SERPER_API_KEY is not set in .env")
        sys.exit(1)

    keyword = os.environ.get("SPIKE_KEYWORD", "plumber")
    lat = float(os.environ.get("SPIKE_LAT", "40.7580"))
    lng = float(os.environ.get("SPIKE_LNG", "-73.9855"))
    zoom = int(os.environ.get("SPIKE_ZOOM", "14"))

    provider = SerperMapsProvider(api_key=api_key)
    print(f"Searching Maps: q={keyword!r} ll=@{lat},{lng},{zoom}z\n")

    result = await provider.search_maps(keyword, lat, lng, zoom=zoom)
    print(f"Returned {len(result.listings)} listings\n")

    for listing in result.listings[:10]:
        reviews = listing.review_count if listing.review_count is not None else "?"
        rating = listing.rating if listing.rating is not None else "?"
        print(
            f"  {listing.rank:2}. {listing.title}  "
            f"({rating} stars, {reviews} reviews)  place_id={listing.place_id}"
        )


if __name__ == "__main__":
    asyncio.run(main())
