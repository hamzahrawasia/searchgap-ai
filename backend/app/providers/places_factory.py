"""Select Google Places profile provider from environment configuration."""

from __future__ import annotations

import os

from app.providers.places_mock import MockPlacesProvider, default_places_fixture_path
from app.providers.places_protocol import PlacesProfileProvider


def get_places_provider() -> PlacesProfileProvider:
    """
    PLACES_PROVIDER:
      - mock (default) — fixture JSON, no API calls
      - google — live Google Places API (New)
    """
    name = os.environ.get("PLACES_PROVIDER", "mock").strip().lower()

    if name == "mock":
        fixture = os.environ.get("PLACES_MOCK_FIXTURE")
        path = fixture if fixture else default_places_fixture_path()
        return MockPlacesProvider(fixture_path=path)

    if name == "google":
        from app.providers.places_google import GooglePlacesProvider

        api_key = os.environ.get("GOOGLE_MAPS_API_KEY", "").strip()
        if not api_key:
            raise ValueError("GOOGLE_MAPS_API_KEY is required when PLACES_PROVIDER=google")
        return GooglePlacesProvider(api_key=api_key)

    raise ValueError(
        f"Unknown PLACES_PROVIDER={name!r}. Expected 'mock' or 'google'."
    )
