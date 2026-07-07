"""Enrich top grid competitors with Google Places profile data."""

from __future__ import annotations

import asyncio

from pydantic import BaseModel, Field

from app.providers.places_models import PlaceProfile
from app.providers.places_protocol import PlacesProfileProvider
from app.scrapers.grid_analysis import CompetitorFrequency, GridAnalysis


class EnrichedCompetitor(BaseModel):
    """Grid ranking stats for a competitor plus their Places profile."""

    grid: CompetitorFrequency
    profile: PlaceProfile


class CompetitorEnrichmentResult(BaseModel):
    """Top competitors from grid analysis with Places API profiles attached."""

    keyword: str
    enriched: list[EnrichedCompetitor] = Field(default_factory=list)
    skipped: list[str] = Field(
        default_factory=list,
        description="Competitor titles skipped because place_id was missing",
    )


async def enrich_top_competitors(
    analysis: GridAnalysis,
    provider: PlacesProfileProvider,
    *,
    max_concurrency: int = 3,
) -> CompetitorEnrichmentResult:
    """
    Fetch Places profiles for each competitor in ``analysis.top_competitors``.

    Competitors without a ``place_id`` are listed in ``skipped`` and omitted
    from ``enriched`` — Google Places lookups require a stable Place ID.
    """
    if max_concurrency < 1:
        raise ValueError("max_concurrency must be >= 1")

    skipped: list[str] = []
    to_enrich: list[CompetitorFrequency] = []
    for competitor in analysis.top_competitors:
        if competitor.place_id:
            to_enrich.append(competitor)
        else:
            skipped.append(competitor.title)

    sem = asyncio.Semaphore(max_concurrency)

    async def _enrich_one(competitor: CompetitorFrequency) -> EnrichedCompetitor | None:
        assert competitor.place_id is not None
        async with sem:
            try:
                profile = await provider.get_place_profile(competitor.place_id)
            except (ValueError, KeyError) as exc:
                skipped.append(f"{competitor.title} ({exc})")
                return None
        return EnrichedCompetitor(grid=competitor, profile=profile)

    results = await asyncio.gather(*[_enrich_one(comp) for comp in to_enrich])
    enriched = [item for item in results if item is not None]

    return CompetitorEnrichmentResult(
        keyword=analysis.keyword,
        enriched=list(enriched),
        skipped=skipped,
    )
