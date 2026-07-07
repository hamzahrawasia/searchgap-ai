"""LangGraph state and result models for Local and Digital Mode audits."""

from __future__ import annotations

from typing import Any, Literal, TypedDict

from pydantic import BaseModel, Field

from app.providers.places_models import PlaceProfile
from app.scrapers.competitor_enrichment import CompetitorEnrichmentResult
from app.scrapers.grid_analysis import GridAnalysis
from app.scrapers.grid_scraper import GridSearchReport
from app.scrapers.serp_models import PageCrawlReport, SerpSearchReport
from app.synthesis.models import ActionItem, DigitalGapSynthesisResult, LocalGapSynthesisResult


class AuditState(TypedDict, total=False):
    """
    Shared LangGraph state for SearchGap audits.

    Intermediate values are stored as JSON-serializable dicts so the graph can
    support checkpointing later. Use ``LocalAuditResult.from_state()`` to
    rehydrate typed Pydantic models for API responses.
    """

    # --- Inputs (set before invoke) ---
    audit_mode: Literal["local_physical", "digital_online"]
    target_keyword: str
    target_place_id: str | None
    target_title: str | None
    center_lat: float
    center_lng: float
    zoom: int
    spacing_km: float
    grid_size: int
    max_concurrency: int
    synthesis_max_attempts: int
    top_n_competitors: int

    # --- Serialized pipeline artifacts ---
    grid_report: dict[str, Any]
    analysis: dict[str, Any]
    enrichment: dict[str, Any]
    target_profile: dict[str, Any]
    synthesis: dict[str, Any]

    # --- Final output (.cursorrules contract) ---
    grid_rankings: list[dict[str, Any]]
    local_competitor_data: dict[str, Any]
    final_action_plan: list[dict[str, Any]]

    # --- Error path ---
    error: str


class LocalAuditResult(BaseModel):
    """Typed result of a completed Local Mode audit graph run."""

    grid_report: GridSearchReport
    analysis: GridAnalysis
    enrichment: CompetitorEnrichmentResult
    target_profile: PlaceProfile
    synthesis: LocalGapSynthesisResult
    final_action_plan: list[ActionItem] = Field(default_factory=list)

    @classmethod
    def from_state(cls, state: AuditState) -> LocalAuditResult:
        if state.get("error"):
            raise ValueError(state["error"])
        required = ("grid_report", "analysis", "enrichment", "target_profile", "synthesis")
        missing = [key for key in required if key not in state]
        if missing:
            raise ValueError(f"Audit graph finished without required fields: {missing}")

        synthesis = LocalGapSynthesisResult.model_validate(state["synthesis"])
        return cls(
            grid_report=GridSearchReport.model_validate(state["grid_report"]),
            analysis=GridAnalysis.model_validate(state["analysis"]),
            enrichment=CompetitorEnrichmentResult.model_validate(state["enrichment"]),
            target_profile=PlaceProfile.model_validate(state["target_profile"]),
            synthesis=synthesis,
            final_action_plan=list(synthesis.action_plan),
        )


class DigitalAuditState(TypedDict, total=False):
    """LangGraph state for Digital Mode audits."""

    audit_mode: Literal["digital_online"]
    target_keyword: str
    target_url: str
    max_serp_results: int
    max_crawl_urls: int
    max_concurrency: int
    synthesis_max_attempts: int

    serp_report: dict[str, Any]
    crawl_report: dict[str, Any]
    synthesis: dict[str, Any]
    top_10_urls: list[str]
    scraped_content_dump: str
    final_action_plan: list[dict[str, Any]]

    error: str


class DigitalAuditResult(BaseModel):
    """Typed result of a completed Digital Mode audit graph run."""

    serp_report: SerpSearchReport
    crawl_report: PageCrawlReport
    synthesis: DigitalGapSynthesisResult
    final_action_plan: list[ActionItem] = Field(default_factory=list)

    @classmethod
    def from_state(cls, state: DigitalAuditState) -> DigitalAuditResult:
        if state.get("error"):
            raise ValueError(state["error"])
        required = ("serp_report", "crawl_report", "synthesis")
        missing = [key for key in required if key not in state]
        if missing:
            raise ValueError(f"Digital audit graph finished without required fields: {missing}")

        synthesis = DigitalGapSynthesisResult.model_validate(state["synthesis"])
        return cls(
            serp_report=SerpSearchReport.model_validate(state["serp_report"]),
            crawl_report=PageCrawlReport.model_validate(state["crawl_report"]),
            synthesis=synthesis,
            final_action_plan=list(synthesis.action_plan),
        )
