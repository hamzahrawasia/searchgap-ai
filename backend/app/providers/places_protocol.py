"""Contract for Google Places profile providers — Google API, mock, or future vendors."""

from __future__ import annotations

from typing import Protocol

from app.providers.places_models import PlaceProfile


class PlacesProfileProvider(Protocol):
    """Fetch a normalized business profile for a Google Place ID."""

    async def get_place_profile(self, place_id: str) -> PlaceProfile:
        """
        Return profile details for ``place_id``.

        Callers must not depend on vendor JSON field names.
        """
        ...
