from pathlib import Path

import pytest

from app.providers.factory import get_maps_provider
from app.providers.places_factory import get_places_provider
from app.providers.places_mock import MockPlacesProvider
from app.scrapers.competitor_enrichment import enrich_top_competitors
from app.scrapers.grid_analysis import analyze_grid_report
from app.scrapers.grid_scraper import run_grid_search


async def test_enrich_top_competitors_end_to_end() -> None:
    maps_provider = get_maps_provider()
    places_provider = get_places_provider()

    report = await run_grid_search(
        maps_provider,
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
    result = await enrich_top_competitors(analysis, places_provider)

    assert result.keyword == "plumber"
    assert len(result.enriched) == 3
    assert result.skipped == []

    ace = result.enriched[0]
    assert ace.grid.title == "Ace Plumbing & Heating"
    assert ace.profile.place_id == "ChIJace_plumbing"
    assert ace.profile.review_velocity_per_month == pytest.approx(18.5)


async def test_enrich_top_competitors_skips_missing_place_id() -> None:
    from app.scrapers.grid_analysis import CompetitorFrequency, GridAnalysis, TargetVisibilitySummary
    from app.providers.models import LocalListing

    places_provider = MockPlacesProvider()
    listing = LocalListing(rank=1, title="No Place ID Shop")
    analysis = GridAnalysis(
        keyword="plumber",
        target=TargetVisibilitySummary(
            local_pack_pct=0.0,
            average_rank=21.0,
            ranked_cells=0,
            total_cells=9,
        ),
        top_competitors=[
            CompetitorFrequency(
                place_id=None,
                title="No Place ID Shop",
                appearances=5,
                avg_rank=1.0,
                listing=listing,
            )
        ],
    )

    result = await enrich_top_competitors(analysis, places_provider)

    assert result.enriched == []
    assert result.skipped == ["No Place ID Shop"]


def test_places_factory_defaults_to_mock(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PLACES_PROVIDER", raising=False)
    provider = get_places_provider()
    assert isinstance(provider, MockPlacesProvider)


def test_places_factory_unknown_provider_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PLACES_PROVIDER", "invalid")
    with pytest.raises(ValueError, match="Unknown PLACES_PROVIDER"):
        get_places_provider()
