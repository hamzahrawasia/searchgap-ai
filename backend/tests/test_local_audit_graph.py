import pytest

from app.graph.local import build_local_audit_graph, run_local_audit
from app.graph.state import LocalAuditResult
from app.providers.factory import get_maps_provider
from app.providers.gap_factory import get_gap_synthesis_provider
from app.providers.places_factory import get_places_provider


def test_build_local_audit_graph_compiles() -> None:
    graph = build_local_audit_graph()
    assert graph is not None


async def test_run_local_audit_end_to_end() -> None:
    result = await run_local_audit(
        keyword="plumber",
        center_lat=40.7580,
        center_lng=-73.9855,
        target_place_id="ChIJjoes_plumbing",
        maps_provider=get_maps_provider(),
        places_provider=get_places_provider(),
        gap_provider=get_gap_synthesis_provider(),
    )

    assert isinstance(result, LocalAuditResult)
    assert result.grid_report.keyword == "plumber"
    assert result.analysis.target.ranked_cells == 9
    assert len(result.enrichment.enriched) == 3
    assert result.target_profile.place_id == "ChIJjoes_plumbing"
    assert result.synthesis.action_plan
    assert result.final_action_plan
    assert result.final_action_plan[0].priority in {"high", "medium", "low"}


async def test_run_local_audit_requires_target_place_id() -> None:
    with pytest.raises(ValueError, match="target_place_id"):
        await run_local_audit(
            keyword="plumber",
            center_lat=40.7580,
            center_lng=-73.9855,
            target_place_id="",
        )
