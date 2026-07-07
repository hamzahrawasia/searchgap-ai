"""HTTP request and response schemas for the SearchGap API."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.graph.state import DigitalAuditResult, LocalAuditResult


class LocalAuditRequest(BaseModel):
    """Payload for starting a Local Mode storefront audit."""

    keyword: str = Field(min_length=1, description="Maps search keyword, e.g. 'emergency plumber'")
    center_lat: float = Field(ge=-90, le=90, description="Grid center latitude")
    center_lng: float = Field(ge=-180, le=180, description="Grid center longitude")
    target_place_id: str = Field(min_length=1, description="Google Place ID of the business being audited")
    target_title: str | None = Field(
        default=None,
        description="Optional business title fallback when place_id matching fails in grid cells",
    )
    zoom: int = Field(default=14, ge=3, le=21)
    spacing_km: float = Field(default=1.0, gt=0, description="Distance between grid cells in km")
    grid_size: int = Field(default=3, ge=1, description="N for an N×N grid (typically 3)")
    max_concurrency: int = Field(default=3, ge=1, description="Max concurrent Maps/Places API calls")
    top_n_competitors: int = Field(default=3, ge=1, description="How many top competitors to enrich")


class LocalAuditResponse(LocalAuditResult):
    """Full Local Mode audit result returned to clients."""

    model_config = {"json_schema_extra": {"title": "LocalAuditResponse"}}


class DigitalAuditRequest(BaseModel):
    """Payload for starting a Digital Mode online audit."""

    keyword: str = Field(min_length=1, description="Organic search keyword, e.g. 'project management software'")
    target_url: str = Field(min_length=1, description="Target website URL to audit")
    max_serp_results: int = Field(default=10, ge=1, le=20)
    max_crawl_urls: int = Field(default=10, ge=1, le=20)
    max_concurrency: int = Field(default=3, ge=1, description="Max concurrent crawl requests")


class DigitalAuditResponse(DigitalAuditResult):
    """Full Digital Mode audit result returned to clients."""

    model_config = {"json_schema_extra": {"title": "DigitalAuditResponse"}}


class HealthResponse(BaseModel):
    status: str = "ok"
