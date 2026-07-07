"""LangGraph node functions for Digital Mode — thin adapters over pipeline steps."""

from __future__ import annotations

from typing import Any, Literal, TypedDict

from langchain_core.runnables import RunnableConfig

from app.graph.state import DigitalAuditState
from app.providers.crawler_factory import get_page_crawler_provider
from app.providers.crawler_protocol import PageCrawlerProvider
from app.providers.gap_factory import get_gap_synthesis_provider
from app.providers.gap_protocol import GapSynthesisProvider
from app.providers.organic_factory import get_organic_search_provider
from app.providers.organic_protocol import OrganicSearchProvider
from app.scrapers.page_crawl import build_scraped_content_dump, run_page_crawl
from app.scrapers.serp_models import PageCrawlReport, SerpSearchReport
from app.scrapers.serp_scraper import run_serp_search
from app.scrapers.url_utils import is_valid_http_url, normalize_url
from app.synthesis.digital_context import build_digital_gap_context
from app.synthesis.digital_gap import synthesize_digital_gap
from app.synthesis.digital_serializer import serialize_digital_gap_payload


class DigitalGraphConfigurable(TypedDict, total=False):
    organic_provider: OrganicSearchProvider
    crawler_provider: PageCrawlerProvider
    gap_provider: GapSynthesisProvider


def _configurable(config: RunnableConfig) -> DigitalGraphConfigurable:
    return config.get("configurable", {})


def _provider(
    configurable: DigitalGraphConfigurable,
    key: Literal["organic_provider", "crawler_provider", "gap_provider"],
    factory: Any,
) -> Any:
    provider = configurable.get(key)
    return factory() if provider is None else provider


async def digital_ingest_node(state: DigitalAuditState) -> DigitalAuditState:
    """Validate digital audit inputs and normalize defaults."""
    keyword = (state.get("target_keyword") or "").strip()
    if not keyword:
        return {"error": "target_keyword is required"}

    target_url = normalize_url(state.get("target_url") or "")
    if not is_valid_http_url(target_url):
        return {"error": "target_url must be a valid http(s) URL"}

    return {
        "audit_mode": "digital_online",
        "target_keyword": keyword,
        "target_url": target_url,
        "max_serp_results": state.get("max_serp_results", 10),
        "max_crawl_urls": state.get("max_crawl_urls", 10),
        "max_concurrency": state.get("max_concurrency", 3),
        "synthesis_max_attempts": state.get("synthesis_max_attempts", 2),
    }


async def serp_scraper_node(state: DigitalAuditState, config: RunnableConfig) -> DigitalAuditState:
    if state.get("error"):
        return {}
    configurable = _configurable(config)
    organic_provider = _provider(configurable, "organic_provider", get_organic_search_provider)

    report = await run_serp_search(
        organic_provider,
        keyword=state["target_keyword"],
        target_url=state["target_url"],
        num=state.get("max_serp_results", 10),
    )
    top_urls = [report.target_url] + [listing.url for listing in report.listings]
    return {
        "serp_report": report.model_dump(mode="json"),
        "top_10_urls": top_urls[:10],
    }


async def deep_crawler_node(state: DigitalAuditState, config: RunnableConfig) -> DigitalAuditState:
    if state.get("error"):
        return {}
    configurable = _configurable(config)
    crawler_provider = _provider(configurable, "crawler_provider", get_page_crawler_provider)

    serp_report = SerpSearchReport.model_validate(state["serp_report"])
    crawl_report = await run_page_crawl(
        crawler_provider,
        serp_report,
        max_urls=state.get("max_crawl_urls", 10),
        max_concurrency=state.get("max_concurrency", 3),
    )
    content_dump = build_scraped_content_dump(crawl_report)
    return {
        "crawl_report": crawl_report.model_dump(mode="json"),
        "scraped_content_dump": content_dump,
    }


async def digital_gap_synthesizer_node(
    state: DigitalAuditState,
    config: RunnableConfig,
) -> DigitalAuditState:
    if state.get("error"):
        return {}
    configurable = _configurable(config)
    gap_provider = _provider(configurable, "gap_provider", get_gap_synthesis_provider)

    serp_report = SerpSearchReport.model_validate(state["serp_report"])
    crawl_report = PageCrawlReport.model_validate(state["crawl_report"])

    synthesis = await synthesize_digital_gap(
        serp_report,
        crawl_report,
        gap_provider,
        scraped_content_dump=state.get("scraped_content_dump"),
        max_attempts=state.get("synthesis_max_attempts", 2),
    )
    return {"synthesis": synthesis.model_dump(mode="json")}


async def digital_output_serializer_node(state: DigitalAuditState) -> DigitalAuditState:
    if state.get("error"):
        return {}
    context = build_digital_gap_context(
        SerpSearchReport.model_validate(state["serp_report"]),
        PageCrawlReport.model_validate(state["crawl_report"]),
        scraped_content_dump=state.get("scraped_content_dump"),
    )
    finalized = serialize_digital_gap_payload(
        state["synthesis"],
        audit_context=context,
    )
    return {
        "synthesis": finalized.model_dump(mode="json"),
        "final_action_plan": [item.model_dump(mode="json") for item in finalized.action_plan],
    }
