import pytest

from app.providers.crawler_factory import get_page_crawler_provider
from app.providers.organic_factory import get_organic_search_provider
from app.scrapers.page_crawl import build_scraped_content_dump, run_page_crawl
from app.scrapers.serp_scraper import run_serp_search
from app.synthesis.digital_context import build_digital_gap_context


async def _sample_context() -> dict:
    serp_report = await run_serp_search(
        get_organic_search_provider(),
        keyword="project management software",
        target_url="https://taskflow.example.com",
    )
    crawl_report = await run_page_crawl(
        get_page_crawler_provider(),
        serp_report,
        max_urls=4,
    )
    return build_digital_gap_context(serp_report, crawl_report)


@pytest.mark.asyncio
async def test_build_digital_gap_context_shape() -> None:
    context = await _sample_context()
    assert context["keyword"] == "project management software"
    assert context["target_url"] == "https://taskflow.example.com"
    assert context["target_page"]["url"] == "https://taskflow.example.com"
    assert context["competitors"]
    assert "scraped_content_dump" in context
    assert "TARGET" in context["scraped_content_dump"]


@pytest.mark.asyncio
async def test_build_scraped_content_dump_truncates() -> None:
    serp_report = await run_serp_search(
        get_organic_search_provider(),
        keyword="project management software",
        target_url="https://taskflow.example.com",
    )
    crawl_report = await run_page_crawl(
        get_page_crawler_provider(),
        serp_report,
        max_urls=3,
    )
    dump = build_scraped_content_dump(crawl_report, max_chars=200)
    assert len(dump) <= 200
