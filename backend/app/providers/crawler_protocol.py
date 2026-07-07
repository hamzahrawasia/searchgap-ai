"""Contract for page crawler providers — BeautifulSoup, mock, or future Firecrawl."""

from __future__ import annotations

from typing import Protocol

from app.scrapers.serp_models import CrawledPage


class PageCrawlerProvider(Protocol):
    """Fetch and extract headings/paragraphs from a web page."""

    async def fetch(self, url: str) -> CrawledPage:
        ...
