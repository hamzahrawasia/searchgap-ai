import pytest
from fastapi.testclient import TestClient

from app.graph.digital import build_digital_audit_graph, run_digital_audit
from app.graph.state import DigitalAuditResult
from app.providers.crawler_factory import get_page_crawler_provider
from app.providers.gap_factory import get_gap_synthesis_provider
from app.providers.organic_factory import get_organic_search_provider


def test_build_digital_audit_graph_compiles() -> None:
    graph = build_digital_audit_graph()
    assert graph is not None


async def test_run_digital_audit_end_to_end() -> None:
    result = await run_digital_audit(
        keyword="project management software",
        target_url="https://taskflow.example.com",
        organic_provider=get_organic_search_provider(),
        crawler_provider=get_page_crawler_provider(),
        gap_provider=get_gap_synthesis_provider(),
    )

    assert isinstance(result, DigitalAuditResult)
    assert result.serp_report.keyword == "project management software"
    assert result.serp_report.target_serp_position == 3
    assert result.crawl_report.target.url == "https://taskflow.example.com"
    assert result.crawl_report.competitors
    assert result.synthesis.action_plan
    assert result.final_action_plan


async def test_run_digital_audit_rejects_invalid_url() -> None:
    with pytest.raises(ValueError, match="valid http"):
        await run_digital_audit(
            keyword="project management software",
            target_url="not-a-url",
        )


async def test_digital_ingest_error_stops_pipeline() -> None:
    graph = build_digital_audit_graph()
    final_state = await graph.ainvoke(
        {
            "audit_mode": "digital_online",
            "target_keyword": "",
            "target_url": "https://taskflow.example.com",
        }
    )
    assert "error" in final_state
    assert "target_keyword" in final_state["error"]
