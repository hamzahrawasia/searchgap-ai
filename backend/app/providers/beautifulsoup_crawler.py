"""BeautifulSoup page crawler — httpx fetch + heading/paragraph extraction."""

from __future__ import annotations

import re

import httpx
from bs4 import BeautifulSoup

from app.scrapers.serp_models import CrawledPage
from app.scrapers.url_utils import normalize_url

_MAX_BODY_BYTES = 512_000
_HEADING_TAGS = ("h1", "h2", "h3", "h4", "h5", "h6")


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def extract_page_content(html: str, *, url: str) -> CrawledPage:
    """Parse HTML into headings and paragraphs for gap analysis."""
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()

    title_tag = soup.find("title")
    title = _clean_text(title_tag.get_text()) if title_tag else ""

    headings: list[str] = []
    for tag_name in _HEADING_TAGS:
        for tag in soup.find_all(tag_name):
            text = _clean_text(tag.get_text())
            if text and text not in headings:
                headings.append(text)

    paragraphs: list[str] = []
    for tag in soup.find_all("p"):
        text = _clean_text(tag.get_text())
        if len(text) < 20:
            continue
        if text not in paragraphs:
            paragraphs.append(text)

    word_count = len(" ".join(headings + paragraphs).split())
    return CrawledPage(
        url=normalize_url(url),
        title=title,
        headings=headings,
        paragraphs=paragraphs,
        word_count=word_count,
        error=None,
    )


class BeautifulSoupCrawlerProvider:
    """PageCrawlerProvider using httpx + BeautifulSoup."""

    def __init__(self, *, timeout_seconds: float = 20.0) -> None:
        self._timeout = timeout_seconds

    async def fetch(self, url: str) -> CrawledPage:
        normalized = normalize_url(url)
        if not normalized:
            return CrawledPage(url=url, error="Invalid URL")

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (compatible; SearchGapBot/1.0; +https://searchgap.ai/bot)"
            ),
            "Accept": "text/html,application/xhtml+xml",
        }

        try:
            async with httpx.AsyncClient(
                timeout=self._timeout,
                follow_redirects=True,
            ) as client:
                response = await client.get(normalized, headers=headers)
                response.raise_for_status()
                content = response.content[:_MAX_BODY_BYTES]
                html = content.decode(response.encoding or "utf-8", errors="replace")
        except httpx.HTTPStatusError as exc:
            return CrawledPage(
                url=normalized,
                error=f"HTTP {exc.response.status_code}: {exc.response.reason_phrase}",
            )
        except Exception as exc:
            return CrawledPage(url=normalized, error=str(exc))

        return extract_page_content(html, url=normalized)
