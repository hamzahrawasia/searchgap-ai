"""Contract for organic Google Search providers — Serper, mock, or future vendors."""

from __future__ import annotations

from typing import Protocol

from app.scrapers.serp_models import SerpListing


class OrganicSearchProvider(Protocol):
    """Fetch top organic Google Search results for a keyword."""

    async def search_organic(self, keyword: str, *, num: int = 10) -> list[SerpListing]:
        """Return organic listings only (no ads)."""
        ...
