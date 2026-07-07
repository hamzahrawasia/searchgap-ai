import pytest

from app.providers.crawler_factory import get_page_crawler_provider
from app.providers.organic_factory import get_organic_search_provider
from app.scrapers.page_crawl import run_page_crawl
from app.scrapers.serp_scraper import run_serp_search


@pytest.mark.asyncio
async def test_run_page_crawl_returns_target_and_competitors() -> None:
    serp_report = await run_serp_search(
        get_organic_search_provider(),
        keyword="project management software",
        target_url="https://taskflow.example.com",
        num=5,
    )
    crawl_report = await run_page_crawl(
        get_page_crawler_provider(),
        serp_report,
        max_urls=4,
        max_concurrency=2,
    )
    assert crawl_report.target.url == "https://taskflow.example.com"
    assert crawl_report.competitors
    assert crawl_report.target.error is None
