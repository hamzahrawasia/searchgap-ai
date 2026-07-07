"""Build provider-agnostic JSON context for digital gap synthesis prompts."""

from __future__ import annotations

from typing import Any

from app.scrapers.page_crawl import build_scraped_content_dump
from app.scrapers.serp_models import PageCrawlReport, SerpSearchReport
from app.scrapers.url_utils import urls_match


def build_digital_gap_context(
    serp_report: SerpSearchReport,
    crawl_report: PageCrawlReport,
    *,
    scraped_content_dump: str | None = None,
) -> dict[str, Any]:
    """Serialize SERP + crawl artifacts into one JSON-serializable dict for the LLM."""
    content_dump = scraped_content_dump or build_scraped_content_dump(crawl_report)

    competitors: list[dict[str, Any]] = []
    for listing in serp_report.listings:
        if urls_match(listing.url, serp_report.target_url):
            continue
        crawled = next(
            (page for page in crawl_report.competitors if urls_match(page.url, listing.url)),
            None,
        )
        competitors.append(
            {
                "serp": listing.model_dump(mode="json"),
                "crawl": crawled.model_dump(mode="json") if crawled else None,
            }
        )

    return {
        "keyword": serp_report.keyword,
        "target_url": serp_report.target_url,
        "target_serp_position": serp_report.target_serp_position,
        "serp_listings": [item.model_dump(mode="json") for item in serp_report.listings],
        "target_page": crawl_report.target.model_dump(mode="json"),
        "competitors": competitors,
        "crawl_skipped": list(crawl_report.skipped),
        "scraped_content_dump": content_dump,
    }
