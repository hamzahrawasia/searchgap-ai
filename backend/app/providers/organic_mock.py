from __future__ import annotations

import json
from pathlib import Path

from app.providers.serper_organic import parse_serper_organic_response
from app.scrapers.serp_models import SerpListing


def default_organic_fixture_path() -> Path:
    return (
        Path(__file__).resolve().parent.parent.parent
        / "tests"
        / "fixtures"
        / "serp_project_management.json"
    )


class MockOrganicSearchProvider:
    """OrganicSearchProvider that loads organic results from a JSON fixture."""

    def __init__(self, fixture_path: Path | str | None = None) -> None:
        path = Path(fixture_path) if fixture_path is not None else default_organic_fixture_path()
        if not path.is_file():
            raise FileNotFoundError(f"Organic search mock fixture not found: {path}")
        self._fixture_path = path
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"Organic fixture must be a JSON object: {path}")
        self._listings = parse_serper_organic_response(
            data,
            keyword=str(data.get("keyword", "mock")),
            num=20,
        )

    async def search_organic(self, keyword: str, *, num: int = 10) -> list[SerpListing]:
        del keyword
        return [listing.model_copy() for listing in self._listings[:num]]
