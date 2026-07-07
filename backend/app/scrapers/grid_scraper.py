"""Run a Maps search at every grid coordinate around a business."""

from __future__ import annotations

import asyncio

from pydantic import BaseModel, Field

from app.providers.models import MapsSearchResult
from app.providers.protocol import MapsSearchProvider
from app.scrapers.grid import GridCell, build_grid_coordinates


class GridCellSearch(BaseModel):
    """One grid cell + the Maps rankings observed from that coordinate."""

    cell: GridCell
    result: MapsSearchResult
    target_rank: int | None = Field(
        default=None,
        description="Rank of the target business at this cell (1-based), or None if unranked",
    )


class GridSearchReport(BaseModel):
    """Aggregate of all grid cell searches for one keyword + center point."""

    keyword: str
    center_lat: float
    center_lng: float
    zoom: int = Field(default=14, ge=3, le=21)
    spacing_km: float = Field(default=1.0, gt=0)
    size: int = Field(default=3, ge=1, description="Odd N for an N×N grid (e.g. 3, 5, 7)")
    cells: list[GridCellSearch] = Field(default_factory=list)

    def by_label(self) -> dict[str, GridCellSearch]:
        return {entry.cell.label: entry for entry in self.cells}


async def run_grid_search(
    provider: MapsSearchProvider,
    *,
    keyword: str,
    center_lat: float,
    center_lng: float,
    zoom: int = 14,
    spacing_km: float = 1.0,
    size: int = 3,
    target_place_id: str | None = None,
    target_title: str | None = None,
    max_concurrency: int = 3,
) -> GridSearchReport:
    """
    Build an N×N grid and run a Maps search from each grid coordinate.

    Notes:
    - Uses a semaphore to avoid blasting the provider with too many concurrent requests.
    - Returns results in a deterministic order matching `build_grid_coordinates()`.
    """
    if max_concurrency < 1:
        raise ValueError("max_concurrency must be >= 1")

    grid = build_grid_coordinates(center_lat, center_lng, spacing_km=spacing_km, size=size)
    sem = asyncio.Semaphore(max_concurrency)

    async def _search_one(cell: GridCell) -> GridCellSearch:
        async with sem:
            result = await provider.search_maps(keyword, cell.lat, cell.lng, zoom=zoom)
        target_rank = result.rank_for_business(place_id=target_place_id, title=target_title)
        return GridCellSearch(cell=cell, result=result, target_rank=target_rank)

    searches = await asyncio.gather(*[_search_one(cell) for cell in grid])
    return GridSearchReport(
        keyword=keyword,
        center_lat=center_lat,
        center_lng=center_lng,
        zoom=zoom,
        spacing_km=spacing_km,
        size=size,
        cells=searches,
    )

