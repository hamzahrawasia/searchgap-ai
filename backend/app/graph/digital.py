"""Build and run the Digital Mode LangGraph audit pipeline."""

from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from app.graph.digital_nodes import (
    deep_crawler_node,
    digital_gap_synthesizer_node,
    digital_ingest_node,
    digital_output_serializer_node,
    serp_scraper_node,
)
from app.graph.state import DigitalAuditResult, DigitalAuditState
from app.providers.crawler_protocol import PageCrawlerProvider
from app.providers.gap_protocol import GapSynthesisProvider
from app.providers.organic_protocol import OrganicSearchProvider


def build_digital_audit_graph() -> CompiledStateGraph:
    """
    Compile the Digital Mode audit graph.

    Topology:
    ingest → serp_scraper → deep_crawler → digital_gap_synthesizer
          → digital_output_serializer → END
    """
    graph = StateGraph(DigitalAuditState)

    graph.add_node("ingest", digital_ingest_node)
    graph.add_node("serp_scraper", serp_scraper_node)
    graph.add_node("deep_crawler", deep_crawler_node)
    graph.add_node("digital_gap_synthesizer", digital_gap_synthesizer_node)
    graph.add_node("digital_output_serializer", digital_output_serializer_node)

    graph.add_edge(START, "ingest")
    graph.add_edge("ingest", "serp_scraper")
    graph.add_edge("serp_scraper", "deep_crawler")
    graph.add_edge("deep_crawler", "digital_gap_synthesizer")
    graph.add_edge("digital_gap_synthesizer", "digital_output_serializer")
    graph.add_edge("digital_output_serializer", END)

    return graph.compile()


async def run_digital_audit(
    *,
    keyword: str,
    target_url: str,
    max_serp_results: int = 10,
    max_crawl_urls: int = 10,
    max_concurrency: int = 3,
    synthesis_max_attempts: int = 2,
    organic_provider: OrganicSearchProvider | None = None,
    crawler_provider: PageCrawlerProvider | None = None,
    gap_provider: GapSynthesisProvider | None = None,
    graph: CompiledStateGraph | None = None,
) -> DigitalAuditResult:
    """Run a full Digital Mode audit through the LangGraph pipeline."""
    initial_state: DigitalAuditState = {
        "audit_mode": "digital_online",
        "target_keyword": keyword,
        "target_url": target_url,
        "max_serp_results": max_serp_results,
        "max_crawl_urls": max_crawl_urls,
        "max_concurrency": max_concurrency,
        "synthesis_max_attempts": synthesis_max_attempts,
    }

    configurable: dict[str, Any] = {}
    if organic_provider is not None:
        configurable["organic_provider"] = organic_provider
    if crawler_provider is not None:
        configurable["crawler_provider"] = crawler_provider
    if gap_provider is not None:
        configurable["gap_provider"] = gap_provider

    compiled = graph or build_digital_audit_graph()
    final_state = await compiled.ainvoke(
        initial_state,
        config={"configurable": configurable},
    )
    return DigitalAuditResult.from_state(final_state)
