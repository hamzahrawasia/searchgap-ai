"""Summarize a grid search report into heatmap metrics and top competitors."""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field

from app.providers.models import LocalListing
from app.scrapers.grid_scraper import GridCellSearch, GridSearchReport

# Industry convention: businesses not in the top ~20 are treated as rank 21+ for averages.
NOT_RANKED_SENTINEL = 21
LOCAL_PACK_MAX_RANK = 3


class GridHeatmapPoint(BaseModel):
    """One dot on the local visibility heatmap."""

    label: str
    lat: float
    lng: float
    rank: int | None = Field(
        default=None,
        description="Target rank at this cell, or None if not ranked",
    )


class TargetVisibilitySummary(BaseModel):
    """How the target business performs across the grid."""

    heatmap: list[GridHeatmapPoint] = Field(default_factory=list)
    local_pack_pct: float = Field(
        ge=0,
        le=1,
        description="Fraction of cells where target rank is 1–3",
    )
    average_rank: float = Field(
        description="Mean rank across cells; unranked cells count as NOT_RANKED_SENTINEL",
    )
    ranked_cells: int = Field(
        ge=0,
        description="Number of cells where the target appeared in results",
    )
    total_cells: int = Field(ge=0)
    best_label: str | None = Field(
        default=None,
        description="Compass label of the cell with the best (lowest) target rank",
    )
    worst_label: str | None = Field(
        default=None,
        description="Compass label of the cell with the worst target rank",
    )


class CompetitorFrequency(BaseModel):
    """How often a competitor appeared across grid cells."""

    place_id: str | None = None
    title: str
    appearances: int = Field(ge=1, description="Number of grid cells listing this business")
    avg_rank: float = Field(ge=1, description="Mean rank when this competitor appeared")
    listing: LocalListing = Field(
        description="Best (lowest) rank snapshot seen for this competitor",
    )


class GridAnalysis(BaseModel):
    """Interpreted output of a full grid scan — ready for UI or downstream AI."""

    keyword: str
    target: TargetVisibilitySummary
    top_competitors: list[CompetitorFrequency] = Field(default_factory=list)


@dataclass
class _CompetitorAccumulator:
    place_id: str | None
    title: str
    appearances: int = 0
    rank_sum: int = 0
    best_listing: LocalListing | None = None

    def record(self, listing: LocalListing) -> None:
        self.appearances += 1
        self.rank_sum += listing.rank
        if self.best_listing is None or listing.rank < self.best_listing.rank:
            self.best_listing = listing


def _normalize_title(title: str) -> str:
    return title.casefold().strip()


def _listing_key(listing: LocalListing) -> str:
    if listing.place_id:
        return f"place:{listing.place_id}"
    return f"title:{_normalize_title(listing.title)}"


def _is_target_listing(
    listing: LocalListing,
    *,
    target_place_id: str | None,
    target_title: str | None,
) -> bool:
    if target_place_id and listing.place_id == target_place_id:
        return True
    if target_title:
        return _normalize_title(listing.title) == _normalize_title(target_title)
    return False


def _effective_rank(rank: int | None, *, not_ranked_rank: int) -> int:
    return rank if rank is not None else not_ranked_rank


def _summarize_target(
    cells: list[GridCellSearch],
    *,
    not_ranked_rank: int,
    local_pack_max_rank: int,
) -> TargetVisibilitySummary:
    if not cells:
        return TargetVisibilitySummary(
            local_pack_pct=0.0,
            average_rank=float(not_ranked_rank),
            ranked_cells=0,
            total_cells=0,
        )

    heatmap: list[GridHeatmapPoint] = []
    effective_ranks: list[int] = []
    ranked_cells = 0
    local_pack_count = 0

    for entry in cells:
        heatmap.append(
            GridHeatmapPoint(
                label=entry.cell.label,
                lat=entry.cell.lat,
                lng=entry.cell.lng,
                rank=entry.target_rank,
            )
        )
        effective = _effective_rank(entry.target_rank, not_ranked_rank=not_ranked_rank)
        effective_ranks.append(effective)
        if entry.target_rank is not None:
            ranked_cells += 1
            if entry.target_rank <= local_pack_max_rank:
                local_pack_count += 1

    best_entry = min(cells, key=lambda e: _effective_rank(e.target_rank, not_ranked_rank=not_ranked_rank))
    worst_entry = max(cells, key=lambda e: _effective_rank(e.target_rank, not_ranked_rank=not_ranked_rank))

    return TargetVisibilitySummary(
        heatmap=heatmap,
        local_pack_pct=local_pack_count / len(cells),
        average_rank=sum(effective_ranks) / len(effective_ranks),
        ranked_cells=ranked_cells,
        total_cells=len(cells),
        best_label=best_entry.cell.label,
        worst_label=worst_entry.cell.label,
    )


def _aggregate_competitors(
    cells: list[GridCellSearch],
    *,
    target_place_id: str | None,
    target_title: str | None,
    top_n: int,
) -> list[CompetitorFrequency]:
    if top_n < 1:
        raise ValueError("top_n must be >= 1")

    accumulators: dict[str, _CompetitorAccumulator] = {}

    for entry in cells:
        for listing in entry.result.listings:
            if _is_target_listing(
                listing,
                target_place_id=target_place_id,
                target_title=target_title,
            ):
                continue

            key = _listing_key(listing)
            if key not in accumulators:
                accumulators[key] = _CompetitorAccumulator(
                    place_id=listing.place_id,
                    title=listing.title,
                )
            accumulators[key].record(listing)

    ranked = sorted(
        accumulators.values(),
        key=lambda acc: (-acc.appearances, acc.rank_sum / acc.appearances),
    )

    results: list[CompetitorFrequency] = []
    for acc in ranked[:top_n]:
        assert acc.best_listing is not None
        results.append(
            CompetitorFrequency(
                place_id=acc.place_id,
                title=acc.title,
                appearances=acc.appearances,
                avg_rank=acc.rank_sum / acc.appearances,
                listing=acc.best_listing,
            )
        )
    return results


def analyze_grid_report(
    report: GridSearchReport,
    *,
    target_place_id: str | None = None,
    target_title: str | None = None,
    top_n: int = 3,
    not_ranked_rank: int = NOT_RANKED_SENTINEL,
    local_pack_max_rank: int = LOCAL_PACK_MAX_RANK,
) -> GridAnalysis:
    """
    Turn raw per-cell search results into heatmap metrics and recurring competitors.

    ``target_place_id`` / ``target_title`` exclude the audited business from the
    competitor list (should match what was passed to ``run_grid_search``).
    """
    if not_ranked_rank < 1:
        raise ValueError("not_ranked_rank must be >= 1")

    target = _summarize_target(
        report.cells,
        not_ranked_rank=not_ranked_rank,
        local_pack_max_rank=local_pack_max_rank,
    )
    top_competitors = _aggregate_competitors(
        report.cells,
        target_place_id=target_place_id,
        target_title=target_title,
        top_n=top_n,
    )
    return GridAnalysis(
        keyword=report.keyword,
        target=target,
        top_competitors=top_competitors,
    )
