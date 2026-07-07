"""Select Maps search provider from environment configuration."""

from __future__ import annotations

import os

from app.providers.mock import MockMapsProvider, default_fixture_path
from app.providers.protocol import MapsSearchProvider


def get_maps_provider() -> MapsSearchProvider:
    """
    MAPS_SEARCH_PROVIDER:
      - mock (default) — fixture JSON, no API calls
      - serper — live Serper.dev Maps API (implemented in serper.py)
    """
    name = os.environ.get("MAPS_SEARCH_PROVIDER", "mock").strip().lower()

    if name == "mock":
        fixture = os.environ.get("MAPS_MOCK_FIXTURE")
        path = fixture if fixture else default_fixture_path()
        return MockMapsProvider(fixture_path=path)

    if name == "serper":
        from app.providers.serper import SerperMapsProvider

        api_key = os.environ.get("SERPER_API_KEY", "").strip()
        if not api_key:
            raise ValueError("SERPER_API_KEY is required when MAPS_SEARCH_PROVIDER=serper")
        return SerperMapsProvider(api_key=api_key)

    raise ValueError(
        f"Unknown MAPS_SEARCH_PROVIDER={name!r}. Expected 'mock' or 'serper'."
    )
