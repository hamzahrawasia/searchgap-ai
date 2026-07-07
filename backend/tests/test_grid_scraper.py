from pathlib import Path

import pytest

from app.providers.mock import MockMapsProvider, default_fixture_path
from app.scrapers.grid_scraper import run_grid_search


@pytest.fixture
def fixture_path() -> Path:
    return default_fixture_path()


async def test_run_grid_search_returns_nine_cells(fixture_path: Path) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)
    report = await run_grid_search(
        provider,
        keyword="plumber",
        center_lat=40.7580,
        center_lng=-73.9855,
        target_place_id="ChIJjoes_plumbing",
    )

    assert report.keyword == "plumber"
    assert report.size == 3
    assert report.zoom == 14
    assert len(report.cells) == 9

    # Deterministic ordering: first cell is NW for 3×3
    assert report.cells[0].cell.label == "NW"


async def test_run_grid_search_populates_target_rank_for_each_cell(fixture_path: Path) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)
    report = await run_grid_search(
        provider,
        keyword="plumber",
        center_lat=40.7580,
        center_lng=-73.9855,
        target_place_id="ChIJjoes_plumbing",
        max_concurrency=2,
    )

    assert all(cell_search.target_rank == 2 for cell_search in report.cells)


async def test_run_grid_search_center_cell_matches_center_coordinates(fixture_path: Path) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)
    center_lat, center_lng = 40.7580, -73.9855
    report = await run_grid_search(
        provider,
        keyword="plumber",
        center_lat=center_lat,
        center_lng=center_lng,
        target_title="Joe's Emergency Plumbing",
    )

    by_label = report.by_label()
    center = by_label["C"]
    assert center.cell.is_center is True
    assert center.result.origin_lat == pytest.approx(center_lat)
    assert center.result.origin_lng == pytest.approx(center_lng)
    assert center.target_rank == 2


def test_run_grid_search_rejects_invalid_concurrency(fixture_path: Path) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)

    async def _call() -> None:
        await run_grid_search(
            provider,
            keyword="plumber",
            center_lat=40.7580,
            center_lng=-73.9855,
            max_concurrency=0,
        )

    with pytest.raises(ValueError, match="max_concurrency"):
        import asyncio

        asyncio.run(_call())

