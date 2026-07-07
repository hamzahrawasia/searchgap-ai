from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.scrapers.serp_models import CrawledPage
from app.scrapers.url_utils import normalize_url


def default_crawler_fixture_path() -> Path:
    return (
        Path(__file__).resolve().parent.parent.parent
        / "tests"
        / "fixtures"
        / "crawl_pages.json"
    )


class MockPageCrawlerProvider:
    """PageCrawlerProvider that returns canned page content from a JSON fixture."""

    def __init__(self, fixture_path: Path | str | None = None) -> None:
        path = Path(fixture_path) if fixture_path is not None else default_crawler_fixture_path()
        if not path.is_file():
            raise FileNotFoundError(f"Crawler mock fixture not found: {path}")
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"Crawler fixture must be a JSON object: {path}")

        pages_raw = data.get("pages")
        if not isinstance(pages_raw, dict):
            raise ValueError(f"Crawler fixture must contain 'pages' object: {path}")

        self._pages: dict[str, CrawledPage] = {}
        for key, value in pages_raw.items():
            if isinstance(value, dict):
                page = CrawledPage.model_validate(value)
                self._pages[normalize_url(str(key))] = page

    def _lookup(self, url: str) -> CrawledPage | None:
        normalized = normalize_url(url)
        if normalized in self._pages:
            return self._pages[normalized].model_copy()
        host = normalized.replace("https://", "").replace("http://", "").split("/")[0]
        for key, page in self._pages.items():
            if host and host in key:
                return page.model_copy()
        return None

    async def fetch(self, url: str) -> CrawledPage:
        page = self._lookup(url)
        if page is not None:
            return page.model_copy(update={"url": normalize_url(url)})
        return CrawledPage(
            url=normalize_url(url) or url,
            error=f"No mock crawl data for {url}",
        )
