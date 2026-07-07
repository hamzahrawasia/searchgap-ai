"""Orchestrate organic SERP search for Digital Mode."""

from __future__ import annotations

from app.providers.organic_protocol import OrganicSearchProvider
from app.scrapers.serp_models import SerpListing, SerpSearchReport
from app.scrapers.url_utils import normalize_url, urls_match


def _find_target_position(listings: list[SerpListing], target_url: str) -> int | None:
    for listing in listings:
        if urls_match(listing.url, target_url):
            return listing.rank
    return None


async def run_serp_search(
    provider: OrganicSearchProvider,
    *,
    keyword: str,
    target_url: str,
    num: int = 10,
) -> SerpSearchReport:
    """Fetch organic SERP listings and detect target URL rank."""
    normalized_target = normalize_url(target_url)
    if not normalized_target:
        raise ValueError("target_url must be a valid http(s) URL")

    listings = await provider.search_organic(keyword, num=num)
    target_position = _find_target_position(listings, normalized_target)

    return SerpSearchReport(
        keyword=keyword,
        target_url=normalized_target,
        listings=listings,
        target_serp_position=target_position,
    )
