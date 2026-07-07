"""Orchestrate Local Mode gap synthesis from grid analysis + enriched competitors."""

from __future__ import annotations

from app.providers.gap_protocol import GapSynthesisProvider
from app.providers.places_models import PlaceProfile
from app.providers.places_protocol import PlacesProfileProvider
from app.scrapers.competitor_enrichment import CompetitorEnrichmentResult
from app.scrapers.grid_analysis import GridAnalysis
from app.synthesis.context import build_local_gap_context
from app.synthesis.models import LocalGapSynthesisResult
from app.synthesis.serializer import GapSerializationError, serialize_local_gap_payload


async def synthesize_local_gap(
    analysis: GridAnalysis,
    enrichment: CompetitorEnrichmentResult,
    target_profile: PlaceProfile,
    provider: GapSynthesisProvider,
    *,
    max_attempts: int = 2,
) -> LocalGapSynthesisResult:
    """
    Compare the target business to enriched competitors and return an action plan.

    ``target_profile`` should come from a Places lookup for the audited business
    (not from the competitor enrichment list).
    """
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")

    context = build_local_gap_context(analysis, enrichment, target_profile)
    last_error: GapSerializationError | None = None
    for _ in range(max_attempts):
        raw = await provider.synthesize_local_gap(context)
        try:
            return serialize_local_gap_payload(raw, audit_context=context)
        except GapSerializationError as exc:
            last_error = exc

    assert last_error is not None
    raise last_error


async def synthesize_local_gap_for_target(
    analysis: GridAnalysis,
    enrichment: CompetitorEnrichmentResult,
    provider: GapSynthesisProvider,
    *,
    target_profile: PlaceProfile | None = None,
    target_place_id: str | None = None,
    places_provider: PlacesProfileProvider | None = None,
) -> LocalGapSynthesisResult:
    """
    Convenience wrapper that fetches the target Places profile when omitted.

    Provide either ``target_profile`` or both ``target_place_id`` and
    ``places_provider``.
    """
    if target_profile is None:
        if not target_place_id or places_provider is None:
            raise ValueError(
                "Provide target_profile or both target_place_id and places_provider"
            )
        target_profile = await places_provider.get_place_profile(target_place_id)

    return await synthesize_local_gap(
        analysis,
        enrichment,
        target_profile,
        provider,
    )
