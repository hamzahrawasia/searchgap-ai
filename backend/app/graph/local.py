"""Build and run the Local Mode LangGraph audit pipeline."""

from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from app.graph.nodes import (
    competitor_profile_node,
    gap_synthesizer_node,
    grid_analysis_node,
    grid_scraper_node,
    ingest_node,
    output_serializer_node,
)
from app.graph.state import AuditState, LocalAuditResult
from app.providers.gap_protocol import GapSynthesisProvider
from app.providers.places_protocol import PlacesProfileProvider
from app.providers.protocol import MapsSearchProvider


def build_local_audit_graph() -> CompiledStateGraph:
    """
    Compile the Local Mode audit graph.

    Topology:
    ingest → grid_scraper → grid_analysis → competitor_profile
          → gap_synthesizer → output_serializer → END
    """
    graph = StateGraph(AuditState)

    graph.add_node("ingest", ingest_node)
    graph.add_node("grid_scraper", grid_scraper_node)
    graph.add_node("grid_analysis", grid_analysis_node)
    graph.add_node("competitor_profile", competitor_profile_node)
    graph.add_node("gap_synthesizer", gap_synthesizer_node)
    graph.add_node("output_serializer", output_serializer_node)

    graph.add_edge(START, "ingest")
    graph.add_edge("ingest", "grid_scraper")
    graph.add_edge("grid_scraper", "grid_analysis")
    graph.add_edge("grid_analysis", "competitor_profile")
    graph.add_edge("competitor_profile", "gap_synthesizer")
    graph.add_edge("gap_synthesizer", "output_serializer")
    graph.add_edge("output_serializer", END)

    return graph.compile()


async def run_local_audit(
    *,
    keyword: str,
    center_lat: float,
    center_lng: float,
    target_place_id: str,
    target_title: str | None = None,
    zoom: int = 14,
    spacing_km: float = 1.0,
    grid_size: int = 3,
    max_concurrency: int = 3,
    synthesis_max_attempts: int = 2,
    top_n_competitors: int = 3,
    maps_provider: MapsSearchProvider | None = None,
    places_provider: PlacesProfileProvider | None = None,
    gap_provider: GapSynthesisProvider | None = None,
    graph: CompiledStateGraph | None = None,
) -> LocalAuditResult:
    """
    Run a full Local Mode audit through the LangGraph pipeline.

    Providers default from environment factories when omitted, matching
    ``spike_grid.py`` behavior.
    """
    initial_state: AuditState = {
        "audit_mode": "local_physical",
        "target_keyword": keyword,
        "target_place_id": target_place_id,
        "target_title": target_title,
        "center_lat": center_lat,
        "center_lng": center_lng,
        "zoom": zoom,
        "spacing_km": spacing_km,
        "grid_size": grid_size,
        "max_concurrency": max_concurrency,
        "synthesis_max_attempts": synthesis_max_attempts,
        "top_n_competitors": top_n_competitors,
    }

    configurable: dict[str, Any] = {}
    if maps_provider is not None:
        configurable["maps_provider"] = maps_provider
    if places_provider is not None:
        configurable["places_provider"] = places_provider
    if gap_provider is not None:
        configurable["gap_provider"] = gap_provider

    compiled = graph or build_local_audit_graph()
    final_state = await compiled.ainvoke(
        initial_state,
        config={"configurable": configurable},
    )
    return LocalAuditResult.from_state(final_state)
