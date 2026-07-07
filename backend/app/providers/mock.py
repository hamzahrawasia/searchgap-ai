from __future__ import annotations

import json
from pathlib import Path

from app.providers.models import LocalListing, MapsSearchResult


def default_fixture_path() -> Path:
    return (
        Path(__file__).resolve().parent.parent.parent
        / "tests"
        / "fixtures"
        / "maps_plumber_manhattan.json"
    )


class MockMapsProvider:
    """MapsSearchProvider that loads listings from a JSON fixture file."""

    def __init__(self, fixture_path: Path | str | None = None) -> None:
        path = Path(fixture_path) if fixture_path is not None else default_fixture_path()
        if not path.is_file():
            raise FileNotFoundError(f"Mock fixture not found: {path}")
        self._fixture_path = path
        self._listings = self._load_listings(path)

    @staticmethod
    def _load_listings(path: Path) -> list[LocalListing]:
        data = json.loads(path.read_text(encoding="utf-8"))
        raw_listings = data.get("listings")
        if not isinstance(raw_listings, list) or not raw_listings:
            raise ValueError(f"Fixture must contain a non-empty 'listings' array: {path}")
        return [LocalListing.model_validate(item) for item in raw_listings]

    async def search_maps(
        self,
        keyword: str,
        lat: float,
        lng: float,
        *,
        zoom: int = 14,
    ) -> MapsSearchResult:
        return MapsSearchResult(
            keyword=keyword,
            origin_lat=lat,
            origin_lng=lng,
            zoom=zoom,
            listings=[listing.model_copy() for listing in self._listings],
        )
