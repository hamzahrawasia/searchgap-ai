"""Contract for Maps search providers — Serper, mock, or future vendors."""

from __future__ import annotations

from typing import Protocol

from app.providers.models import MapsSearchResult


class MapsSearchProvider(Protocol):
    """Fetch Google Maps local rankings for a keyword at a GPS origin."""

    async def search_maps(
        self,
        keyword: str,
        lat: float,
        lng: float,
        *,
        zoom: int = 14,
    ) -> MapsSearchResult:
        """
        Run a local Maps search as if the user were at ``(lat, lng)``.

        Returns normalized listings; callers must not depend on vendor JSON shape.
        """
        ...
