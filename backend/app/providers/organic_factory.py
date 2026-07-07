"""Select organic search provider from environment configuration."""

from __future__ import annotations

import os

from app.providers.organic_mock import MockOrganicSearchProvider, default_organic_fixture_path
from app.providers.organic_protocol import OrganicSearchProvider


def get_organic_search_provider() -> OrganicSearchProvider:
    """
    ORGANIC_SEARCH_PROVIDER:
      - mock (default) — fixture JSON, no API calls
      - serper — live Serper.dev Search API (reuses SERPER_API_KEY)
    """
    name = os.environ.get("ORGANIC_SEARCH_PROVIDER", "mock").strip().lower()

    if name == "mock":
        fixture = os.environ.get("ORGANIC_MOCK_FIXTURE")
        path = fixture if fixture else default_organic_fixture_path()
        return MockOrganicSearchProvider(fixture_path=path)

    if name == "serper":
        from app.providers.serper_organic import SerperOrganicProvider

        api_key = os.environ.get("SERPER_API_KEY", "").strip()
        if not api_key:
            raise ValueError("SERPER_API_KEY is required when ORGANIC_SEARCH_PROVIDER=serper")
        return SerperOrganicProvider(api_key=api_key)

    raise ValueError(
        f"Unknown ORGANIC_SEARCH_PROVIDER={name!r}. Expected 'mock' or 'serper'."
    )
