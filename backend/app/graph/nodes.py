"""LangGraph node functions — thin adapters over existing pipeline steps."""

from __future__ import annotations

from typing import Any, Literal, TypedDict

from langchain_core.runnables import RunnableConfig

from app.graph.state import AuditState
from app.providers.factory import get_maps_provider
from app.providers.gap_factory import get_gap_synthesis_provider
from app.providers.gap_protocol import GapSynthesisProvider
from app.providers.places_factory import get_places_provider
from app.providers.places_models import PlaceProfile
from app.providers.places_protocol import PlacesProfileProvider
from app.providers.protocol import MapsSearchProvider
from app.scrapers.competitor_enrichment import CompetitorEnrichmentResult, enrich_top_competitors
from app.scrapers.grid_analysis import GridAnalysis, analyze_grid_report
from app.scrapers.grid_scraper import GridSearchReport, run_grid_search
from app.synthesis.context import build_local_gap_context
from app.synthesis.local_gap import synthesize_local_gap
from app.synthesis.serializer import serialize_local_gap_payload


class GraphConfigurable(TypedDict, total=False):
    maps_provider: MapsSearchProvider
    places_provider: PlacesProfileProvider
    gap_provider: GapSynthesisProvider


def _configurable(config: RunnableConfig) -> GraphConfigurable:
    return config.get("configurable", {})


def _provider(
    configurable: GraphConfigurable,
    key: Literal["maps_provider", "places_provider", "gap_provider"],
    factory: Any,
) -> Any:
    provider = configurable.get(key)
    return factory() if provider is None else provider


async def ingest_node(state: AuditState) -> AuditState:
    """Validate inputs and normalize defaults before routing."""
    audit_mode = state.get("audit_mode", "local_physical")
    if audit_mode != "local_physical":
        return {"error": f"Unsupported audit_mode={audit_mode!r} for local graph"}

    keyword = (state.get("target_keyword") or "").strip()
    if not keyword:
        return {"error": "target_keyword is required"}

    if state.get("center_lat") is None or state.get("center_lng") is None:
        return {"error": "center_lat and center_lng are required for local_physical audits"}

    return {
        "audit_mode": audit_mode,
        "target_keyword": keyword,
        "zoom": state.get("zoom", 14),
        "spacing_km": state.get("spacing_km", 1.0),
        "grid_size": state.get("grid_size", 3),
        "max_concurrency": state.get("max_concurrency", 3),
        "synthesis_max_attempts": state.get("synthesis_max_attempts", 2),
        "top_n_competitors": state.get("top_n_competitors", 3),
    }


async def grid_scraper_node(state: AuditState, config: RunnableConfig) -> AuditState:
    if state.get("error"):
        return {}
    configurable = _configurable(config)
    maps_provider = _provider(configurable, "maps_provider", get_maps_provider)

    report = await run_grid_search(
        maps_provider,
        keyword=state["target_keyword"],
        center_lat=state["center_lat"],
        center_lng=state["center_lng"],
        zoom=state.get("zoom", 14),
        spacing_km=state.get("spacing_km", 1.0),
        size=state.get("grid_size", 3),
        target_place_id=state.get("target_place_id"),
        target_title=state.get("target_title"),
        max_concurrency=state.get("max_concurrency", 3),
    )
    payload = report.model_dump(mode="json")
    return {
        "grid_report": payload,
        "grid_rankings": payload["cells"],
    }


async def grid_analysis_node(state: AuditState) -> AuditState:
    if state.get("error"):
        return {}
    report = GridSearchReport.model_validate(state["grid_report"])
    analysis = analyze_grid_report(
        report,
        target_place_id=state.get("target_place_id"),
        target_title=state.get("target_title"),
        top_n=state.get("top_n_competitors", 3),
    )
    return {"analysis": analysis.model_dump(mode="json")}


async def competitor_profile_node(state: AuditState, config: RunnableConfig) -> AuditState:
    if state.get("error"):
        return {}
    configurable = _configurable(config)
    places_provider = _provider(configurable, "places_provider", get_places_provider)

    analysis = GridAnalysis.model_validate(state["analysis"])
    enrichment = await enrich_top_competitors(analysis, places_provider)

    target_place_id = state.get("target_place_id")
    if not target_place_id:
        return {"error": "target_place_id is required for competitor enrichment and gap synthesis"}

    target_profile = await places_provider.get_place_profile(target_place_id)
    enrichment_payload = enrichment.model_dump(mode="json")
    target_payload = target_profile.model_dump(mode="json")

    return {
        "enrichment": enrichment_payload,
        "target_profile": target_payload,
        "local_competitor_data": {
            "target_profile": target_payload,
            "enriched_competitors": enrichment_payload["enriched"],
            "skipped": enrichment_payload["skipped"],
        },
    }


async def gap_synthesizer_node(state: AuditState, config: RunnableConfig) -> AuditState:
    if state.get("error"):
        return {}
    """Gap Synthesizer node — Gemini (or mock) reasoning over audit context."""
    configurable = _configurable(config)
    gap_provider = _provider(configurable, "gap_provider", get_gap_synthesis_provider)

    analysis = GridAnalysis.model_validate(state["analysis"])
    enrichment = CompetitorEnrichmentResult.model_validate(state["enrichment"])
    target_profile = PlaceProfile.model_validate(state["target_profile"])

    synthesis = await synthesize_local_gap(
        analysis,
        enrichment,
        target_profile,
        gap_provider,
        max_attempts=state.get("synthesis_max_attempts", 2),
    )
    return {"synthesis": synthesis.model_dump(mode="json")}


async def output_serializer_node(state: AuditState) -> AuditState:
    if state.get("error"):
        return {}
    """Output Serializer node — enforce strict final contract for API/UI."""
    context = build_local_gap_context(
        GridAnalysis.model_validate(state["analysis"]),
        CompetitorEnrichmentResult.model_validate(state["enrichment"]),
        PlaceProfile.model_validate(state["target_profile"]),
    )
    finalized = serialize_local_gap_payload(
        state["synthesis"],
        audit_context=context,
    )
    return {
        "synthesis": finalized.model_dump(mode="json"),
        "final_action_plan": [item.model_dump(mode="json") for item in finalized.action_plan],
    }
