import pytest

from app.providers.organic_factory import get_organic_search_provider
from app.scrapers.serp_scraper import run_serp_search


@pytest.mark.asyncio
async def test_run_serp_search_finds_target_position() -> None:
    report = await run_serp_search(
        get_organic_search_provider(),
        keyword="project management software",
        target_url="https://taskflow.example.com",
        num=10,
    )
    assert report.target_serp_position == 3
    assert any(item.url == "https://taskflow.example.com" for item in report.listings)
