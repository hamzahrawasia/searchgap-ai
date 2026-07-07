from pathlib import Path

import pytest

from app.providers.mock import MockMapsProvider, default_fixture_path
from app.scrapers.grid_analysis import (
    NOT_RANKED_SENTINEL,
    analyze_grid_report,
)
from app.scrapers.grid_scraper import run_grid_search


@pytest.fixture
def fixture_path() -> Path:
    return default_fixture_path()


async def test_analyze_grid_report_target_metrics(fixture_path: Path) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)
    report = await run_grid_search(
        provider,
        keyword="plumber",
        center_lat=40.7580,
        center_lng=-73.9855,
        target_place_id="ChIJjoes_plumbing",
    )

    analysis = analyze_grid_report(
        report,
        target_place_id="ChIJjoes_plumbing",
    )

    assert analysis.keyword == "plumber"
    assert len(analysis.target.heatmap) == 9
    assert analysis.target.total_cells == 9
    assert analysis.target.ranked_cells == 9
    assert analysis.target.local_pack_pct == pytest.approx(1.0)
    assert analysis.target.average_rank == pytest.approx(2.0)
    assert analysis.target.best_label == "NW"
    assert analysis.target.worst_label == "NW"


async def test_analyze_grid_report_heatmap_matches_cell_labels(fixture_path: Path) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)
    report = await run_grid_search(
        provider,
        keyword="plumber",
        center_lat=40.7580,
        center_lng=-73.9855,
        target_place_id="ChIJjoes_plumbing",
    )

    analysis = analyze_grid_report(
        report,
        target_place_id="ChIJjoes_plumbing",
    )

    assert analysis.target.heatmap[0].label == "NW"
    assert analysis.target.heatmap[0].rank == 2
    center = next(p for p in analysis.target.heatmap if p.label == "C")
    assert center.lat == pytest.approx(40.7580)
    assert center.lng == pytest.approx(-73.9855)


async def test_analyze_grid_report_top_competitors_exclude_target(fixture_path: Path) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)
    report = await run_grid_search(
        provider,
        keyword="plumber",
        center_lat=40.7580,
        center_lng=-73.9855,
        target_place_id="ChIJjoes_plumbing",
    )

    analysis = analyze_grid_report(
        report,
        target_place_id="ChIJjoes_plumbing",
        top_n=3,
    )

    assert len(analysis.top_competitors) == 3
    titles = [c.title for c in analysis.top_competitors]
    assert "Joe's Emergency Plumbing" not in titles
    assert titles[0] == "Ace Plumbing & Heating"
    assert analysis.top_competitors[0].appearances == 9
    assert analysis.top_competitors[0].avg_rank == pytest.approx(1.0)
    assert analysis.top_competitors[1].title == "Metro Pipe Masters"
    assert analysis.top_competitors[2].title == "Quick Fix Plumbing NYC"


async def test_analyze_grid_report_unranked_target_uses_sentinel_for_average(
    fixture_path: Path,
) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)
    report = await run_grid_search(
        provider,
        keyword="plumber",
        center_lat=40.7580,
        center_lng=-73.9855,
    )

    analysis = analyze_grid_report(report)

    assert analysis.target.ranked_cells == 0
    assert analysis.target.local_pack_pct == pytest.approx(0.0)
    assert analysis.target.average_rank == pytest.approx(float(NOT_RANKED_SENTINEL))


def test_analyze_grid_report_rejects_invalid_top_n(fixture_path: Path) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)

    async def _run() -> None:
        report = await run_grid_search(
            provider,
            keyword="plumber",
            center_lat=40.7580,
            center_lng=-73.9855,
        )
        analyze_grid_report(report, top_n=0)

    with pytest.raises(ValueError, match="top_n"):
        import asyncio

        asyncio.run(_run())
