from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import (
    CrawlerProviderDep,
    GapProviderDep,
    MapsProviderDep,
    OrganicProviderDep,
    PlacesProviderDep,
)
from app.api.schemas import (
    DigitalAuditRequest,
    DigitalAuditResponse,
    LocalAuditRequest,
    LocalAuditResponse,
)
from app.graph.digital import run_digital_audit
from app.graph.local import run_local_audit

router = APIRouter(prefix="/audit", tags=["audit"])


@router.post("/local", response_model=LocalAuditResponse)
async def create_local_audit(
    body: LocalAuditRequest,
    maps_provider: MapsProviderDep,
    places_provider: PlacesProviderDep,
    gap_provider: GapProviderDep,
) -> LocalAuditResponse:
    """
    Run a full Local Mode audit: grid scan → analysis → enrichment → gap synthesis.

    Uses provider configuration from environment variables (mock by default).
    """
    result = await run_local_audit(
        keyword=body.keyword,
        center_lat=body.center_lat,
        center_lng=body.center_lng,
        target_place_id=body.target_place_id,
        target_title=body.target_title,
        zoom=body.zoom,
        spacing_km=body.spacing_km,
        grid_size=body.grid_size,
        max_concurrency=body.max_concurrency,
        top_n_competitors=body.top_n_competitors,
        maps_provider=maps_provider,
        places_provider=places_provider,
        gap_provider=gap_provider,
    )
    return result


@router.post("/digital", response_model=DigitalAuditResponse)
async def create_digital_audit(
    body: DigitalAuditRequest,
    organic_provider: OrganicProviderDep,
    crawler_provider: CrawlerProviderDep,
    gap_provider: GapProviderDep,
) -> DigitalAuditResponse:
    """
    Run a full Digital Mode audit: SERP → crawl → gap synthesis.

    Uses provider configuration from environment variables (mock by default).
    """
    result = await run_digital_audit(
        keyword=body.keyword,
        target_url=body.target_url,
        max_serp_results=body.max_serp_results,
        max_crawl_urls=body.max_crawl_urls,
        max_concurrency=body.max_concurrency,
        organic_provider=organic_provider,
        crawler_provider=crawler_provider,
        gap_provider=gap_provider,
    )
    return result
