import pytest

from app.providers.factory import get_maps_provider
from app.providers.gap_factory import get_gap_synthesis_provider
from app.providers.gap_mock import MockGapSynthesisProvider
from app.providers.gap_protocol import GapSynthesisProvider
from app.providers.places_factory import get_places_provider
from app.scrapers.competitor_enrichment import enrich_top_competitors
from app.scrapers.grid_analysis import analyze_grid_report
from app.scrapers.grid_scraper import run_grid_search
from app.synthesis.local_gap import synthesize_local_gap, synthesize_local_gap_for_target
from app.synthesis.models import LocalGapSynthesisResult
from app.synthesis.serializer import GapSerializationError


async def test_synthesize_local_gap_end_to_end() -> None:
    maps_provider = get_maps_provider()
    places_provider = get_places_provider()
    gap_provider = get_gap_synthesis_provider()

    report = await run_grid_search(
        maps_provider,
        keyword="plumber",
        center_lat=40.7580,
        center_lng=-73.9855,
        target_place_id="ChIJjoes_plumbing",
    )
    analysis = analyze_grid_report(report, target_place_id="ChIJjoes_plumbing")
    enrichment = await enrich_top_competitors(analysis, places_provider)
    target_profile = await places_provider.get_place_profile("ChIJjoes_plumbing")

    result = await synthesize_local_gap(
        analysis,
        enrichment,
        target_profile,
        gap_provider,
    )

    assert isinstance(result, LocalGapSynthesisResult)
    assert result.keyword == "plumber"
    assert result.target_name == "Joe's Emergency Plumbing"
    assert result.action_plan
    assert result.action_plan[0].priority in {"high", "medium", "low"}
    assert result.gaps_identified


async def test_synthesize_local_gap_for_target_fetches_profile() -> None:
    maps_provider = get_maps_provider()
    places_provider = get_places_provider()
    gap_provider = get_gap_synthesis_provider()

    report = await run_grid_search(
        maps_provider,
        keyword="plumber",
        center_lat=40.7580,
        center_lng=-73.9855,
        target_place_id="ChIJjoes_plumbing",
    )
    analysis = analyze_grid_report(report, target_place_id="ChIJjoes_plumbing")
    enrichment = await enrich_top_competitors(analysis, places_provider)

    result = await synthesize_local_gap_for_target(
        analysis,
        enrichment,
        gap_provider,
        target_place_id="ChIJjoes_plumbing",
        places_provider=places_provider,
    )

    assert result.target_name == "Joe's Emergency Plumbing"


async def test_synthesize_local_gap_for_target_requires_profile_or_lookup() -> None:
    gap_provider = get_gap_synthesis_provider()
    from app.scrapers.grid_analysis import GridAnalysis, TargetVisibilitySummary

    analysis = GridAnalysis(
        keyword="plumber",
        target=TargetVisibilitySummary(
            local_pack_pct=0.0,
            average_rank=21.0,
            ranked_cells=0,
            total_cells=9,
        ),
    )
    from app.scrapers.competitor_enrichment import CompetitorEnrichmentResult

    enrichment = CompetitorEnrichmentResult(keyword="plumber")

    with pytest.raises(ValueError, match="target_profile"):
        await synthesize_local_gap_for_target(
            analysis,
            enrichment,
            gap_provider,
        )


def test_gap_factory_defaults_to_mock(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GAP_SYNTHESIS_PROVIDER", raising=False)
    provider = get_gap_synthesis_provider()
    assert isinstance(provider, MockGapSynthesisProvider)


def test_gap_factory_unknown_provider_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GAP_SYNTHESIS_PROVIDER", "invalid")
    with pytest.raises(ValueError, match="Unknown GAP_SYNTHESIS_PROVIDER"):
        get_gap_synthesis_provider()


class _FlakyGapProvider:
    def __init__(self) -> None:
        self.calls = 0

    async def synthesize_local_gap(self, context: dict[str, object]) -> dict[str, object]:
        del context
        self.calls += 1
        if self.calls == 1:
            return {"keyword": "plumber", "target_name": "Joe's Emergency Plumbing"}
        return {
            "keyword": "plumber",
            "target_name": "Joe's Emergency Plumbing",
            "summary": "Recovered on retry.",
            "gaps_identified": ["Visibility gap"],
            "action_plan": [
                {
                    "priority": "high",
                    "category": "reviews",
                    "title": "Ask for reviews",
                    "description": "Request reviews after each completed service.",
                    "rationale": "Competitor has more reviews.",
                }
            ],
        }


@pytest.mark.asyncio
async def test_synthesize_local_gap_retries_on_invalid_output() -> None:
    maps_provider = get_maps_provider()
    places_provider = get_places_provider()
    report = await run_grid_search(
        maps_provider,
        keyword="plumber",
        center_lat=40.7580,
        center_lng=-73.9855,
        target_place_id="ChIJjoes_plumbing",
    )
    analysis = analyze_grid_report(report, target_place_id="ChIJjoes_plumbing")
    enrichment = await enrich_top_competitors(analysis, places_provider)
    target_profile = await places_provider.get_place_profile("ChIJjoes_plumbing")

    provider: GapSynthesisProvider = _FlakyGapProvider()
    result = await synthesize_local_gap(
        analysis,
        enrichment,
        target_profile,
        provider,
        max_attempts=2,
    )
    assert result.summary == "Recovered on retry."


@pytest.mark.asyncio
async def test_synthesize_local_gap_raises_after_retry_exhaustion() -> None:
    maps_provider = get_maps_provider()
    places_provider = get_places_provider()
    report = await run_grid_search(
        maps_provider,
        keyword="plumber",
        center_lat=40.7580,
        center_lng=-73.9855,
        target_place_id="ChIJjoes_plumbing",
    )
    analysis = analyze_grid_report(report, target_place_id="ChIJjoes_plumbing")
    enrichment = await enrich_top_competitors(analysis, places_provider)
    target_profile = await places_provider.get_place_profile("ChIJjoes_plumbing")

    class _AlwaysBadProvider:
        async def synthesize_local_gap(self, context: dict[str, object]) -> dict[str, object]:
            del context
            return {"keyword": "plumber", "summary": "Missing required fields"}

    with pytest.raises(GapSerializationError):
        await synthesize_local_gap(
            analysis,
            enrichment,
            target_profile,
            _AlwaysBadProvider(),
            max_attempts=2,
        )
