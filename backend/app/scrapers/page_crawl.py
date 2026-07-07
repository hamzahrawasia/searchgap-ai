"""Orchestrate competitor page crawling for Digital Mode."""

from __future__ import annotations

import asyncio

from app.providers.crawler_protocol import PageCrawlerProvider
from app.scrapers.serp_models import CrawledPage, PageCrawlReport, SerpSearchReport
from app.scrapers.url_utils import normalize_url, urls_match

_MAX_DUMP_CHARS = 80_000
_MAX_HEADINGS_PER_PAGE = 30
_MAX_PARAGRAPHS_PER_PAGE = 20


def _competitor_urls(serp_report: SerpSearchReport, *, max_urls: int) -> list[str]:
    urls: list[str] = []
    seen: set[str] = set()
    for listing in serp_report.listings:
        if urls_match(listing.url, serp_report.target_url):
            continue
        normalized = normalize_url(listing.url)
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        urls.append(normalized)
        if len(urls) >= max_urls:
            break
    return urls


async def _fetch_with_semaphore(
    provider: PageCrawlerProvider,
    url: str,
    semaphore: asyncio.Semaphore,
) -> CrawledPage:
    async with semaphore:
        return await provider.fetch(url)


def build_scraped_content_dump(
    crawl_report: PageCrawlReport,
    *,
    max_chars: int = _MAX_DUMP_CHARS,
) -> str:
    """Build markdown-ish text dump for LLM context."""
    sections: list[str] = []

    def append_page(label: str, page: CrawledPage) -> None:
        if page.error:
            sections.append(f"## {label}: {page.url}\nERROR: {page.error}\n")
            return
        headings = page.headings[:_MAX_HEADINGS_PER_PAGE]
        paragraphs = page.paragraphs[:_MAX_PARAGRAPHS_PER_PAGE]
        block = [
            f"## {label}: {page.url}",
            f"Title: {page.title or '(no title)'}",
            f"Word count: {page.word_count}",
        ]
        if headings:
            block.append("### Headings")
            block.extend(f"- {h}" for h in headings)
        if paragraphs:
            block.append("### Paragraphs")
            block.extend(paragraphs)
        sections.append("\n".join(block) + "\n")

    append_page("TARGET", crawl_report.target)
    for index, page in enumerate(crawl_report.competitors, start=1):
        append_page(f"COMPETITOR {index}", page)

    dump = "\n".join(sections)
    if len(dump) <= max_chars:
        return dump
    return dump[: max_chars - 20] + "\n\n[TRUNCATED]"


async def run_page_crawl(
    provider: PageCrawlerProvider,
    serp_report: SerpSearchReport,
    *,
    max_urls: int = 10,
    max_concurrency: int = 3,
) -> PageCrawlReport:
    """
    Crawl target URL and top competitor pages from SERP.

    Failed competitor crawls are recorded in ``skipped``; audit continues when
    at least one competitor page succeeds.
    """
    if max_urls < 1:
        raise ValueError("max_urls must be >= 1")
    if max_concurrency < 1:
        raise ValueError("max_concurrency must be >= 1")

    semaphore = asyncio.Semaphore(max_concurrency)
    target_page = await _fetch_with_semaphore(
        provider,
        serp_report.target_url,
        semaphore,
    )

    competitor_url_list = _competitor_urls(
        serp_report,
        max_urls=max(0, max_urls - 1),
    )
    competitor_tasks = [
        _fetch_with_semaphore(provider, url, semaphore) for url in competitor_url_list
    ]
    competitor_pages = await asyncio.gather(*competitor_tasks) if competitor_tasks else []

    competitors: list[CrawledPage] = []
    skipped: list[str] = []
    for page in competitor_pages:
        if page.error:
            skipped.append(f"{page.url}: {page.error}")
        else:
            competitors.append(page)

    if not competitors and competitor_url_list:
        raise ValueError(
            "All competitor page crawls failed. Check URLs or try mock crawler for development."
        )

    return PageCrawlReport(
        target=target_page,
        competitors=competitors,
        skipped=skipped,
    )
