"""Select page crawler provider from environment configuration."""

from __future__ import annotations

import os

from app.providers.beautifulsoup_crawler import BeautifulSoupCrawlerProvider
from app.providers.crawler_mock import MockPageCrawlerProvider, default_crawler_fixture_path
from app.providers.crawler_protocol import PageCrawlerProvider


def get_page_crawler_provider() -> PageCrawlerProvider:
    """
    PAGE_CRAWLER_PROVIDER:
      - mock (default) — fixture JSON, no HTTP calls
      - beautifulsoup — live httpx + BeautifulSoup fetch
    """
    name = os.environ.get("PAGE_CRAWLER_PROVIDER", "mock").strip().lower()

    if name == "mock":
        fixture = os.environ.get("CRAWLER_MOCK_FIXTURE")
        path = fixture if fixture else default_crawler_fixture_path()
        return MockPageCrawlerProvider(fixture_path=path)

    if name == "beautifulsoup":
        return BeautifulSoupCrawlerProvider()

    raise ValueError(
        f"Unknown PAGE_CRAWLER_PROVIDER={name!r}. Expected 'mock' or 'beautifulsoup'."
    )
