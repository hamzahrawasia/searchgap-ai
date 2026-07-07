from pathlib import Path

import pytest

from app.providers.places_models import PlaceProfile
from app.scrapers.competitor_enrichment import CompetitorEnrichmentResult, EnrichedCompetitor
from app.scrapers.grid_analysis import (
    CompetitorFrequency,
    GridAnalysis,
    TargetVisibilitySummary,
)
from app.providers.models import LocalListing
from app.synthesis.context import build_local_gap_context


def _sample_analysis() -> GridAnalysis:
    listing = LocalListing(rank=2, title="Joe's Emergency Plumbing", place_id="ChIJjoes_plumbing")
    return GridAnalysis(
        keyword="plumber",
        target=TargetVisibilitySummary(
            local_pack_pct=1.0,
            average_rank=2.0,
            ranked_cells=9,
            total_cells=9,
            best_label="C",
            worst_label="C",
        ),
        top_competitors=[
            CompetitorFrequency(
                place_id="ChIJace_plumbing",
                title="Ace Plumbing & Heating",
                appearances=9,
                avg_rank=1.0,
                listing=LocalListing(rank=1, title="Ace Plumbing & Heating", place_id="ChIJace_plumbing"),
            )
        ],
    )


def _sample_enrichment() -> CompetitorEnrichmentResult:
    ace_listing = LocalListing(rank=1, title="Ace Plumbing & Heating", place_id="ChIJace_plumbing")
    ace_grid = CompetitorFrequency(
        place_id="ChIJace_plumbing",
        title="Ace Plumbing & Heating",
        appearances=9,
        avg_rank=1.0,
        listing=ace_listing,
    )
    ace_profile = PlaceProfile(
        place_id="ChIJace_plumbing",
        name="Ace Plumbing & Heating",
        rating=4.8,
        review_count=312,
        primary_category="Plumber",
    )
    return CompetitorEnrichmentResult(
        keyword="plumber",
        enriched=[EnrichedCompetitor(grid=ace_grid, profile=ace_profile)],
        skipped=[],
    )


def _sample_target_profile() -> PlaceProfile:
    return PlaceProfile(
        place_id="ChIJjoes_plumbing",
        name="Joe's Emergency Plumbing",
        rating=4.5,
        review_count=189,
        primary_category="Plumber",
    )


def test_build_local_gap_context_structure() -> None:
    context = build_local_gap_context(
        _sample_analysis(),
        _sample_enrichment(),
        _sample_target_profile(),
    )

    assert context["keyword"] == "plumber"
    assert context["target"]["profile"]["place_id"] == "ChIJjoes_plumbing"
    assert context["target"]["visibility"]["average_rank"] == pytest.approx(2.0)
    assert len(context["competitors"]) == 1
    assert context["competitors"][0]["grid_stats"]["avg_rank"] == pytest.approx(1.0)
    assert context["competitors"][0]["profile"]["review_count"] == 312
    assert context["enrichment_skipped"] == []
