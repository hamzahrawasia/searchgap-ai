"""Build provider-agnostic JSON context for local gap synthesis prompts."""

from __future__ import annotations

from typing import Any

from app.providers.places_models import PlaceProfile
from app.scrapers.competitor_enrichment import CompetitorEnrichmentResult
from app.scrapers.grid_analysis import GridAnalysis


def build_local_gap_context(
    analysis: GridAnalysis,
    enrichment: CompetitorEnrichmentResult,
    target_profile: PlaceProfile,
) -> dict[str, Any]:
    """
    Serialize grid analysis, target profile, and enriched competitors into one
    JSON-serializable dict for the LLM prompt.
    """
    competitors: list[dict[str, Any]] = []
    for item in enrichment.enriched:
        competitors.append(
            {
                "grid_stats": {
                    "title": item.grid.title,
                    "place_id": item.grid.place_id,
                    "appearances": item.grid.appearances,
                    "avg_rank": item.grid.avg_rank,
                },
                "profile": item.profile.model_dump(mode="json"),
            }
        )

    return {
        "keyword": analysis.keyword,
        "target": {
            "profile": target_profile.model_dump(mode="json"),
            "visibility": analysis.target.model_dump(mode="json"),
        },
        "competitors": competitors,
        "enrichment_skipped": list(enrichment.skipped),
    }
