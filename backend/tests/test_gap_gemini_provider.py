import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.providers.gap_gemini import GeminiGapSynthesisProvider
from app.synthesis.models import LocalGapSynthesisResult


def _sample_synthesis_dict() -> dict:
    return LocalGapSynthesisResult(
        keyword="plumber",
        target_name="Joe's Emergency Plumbing",
        summary="Test summary for unit test.",
        gaps_identified=["Gap one"],
        action_plan=[
            {
                "priority": "high",
                "category": "reviews",
                "title": "Get more reviews",
                "description": "Ask customers for reviews after each job.",
                "rationale": "Competitor has 300 reviews vs your 100.",
            }
        ],
    ).model_dump(mode="json")


@pytest.mark.asyncio
async def test_gemini_gap_provider_parses_structured_response() -> None:
    mock_response = MagicMock()
    mock_response.text = json.dumps(_sample_synthesis_dict())

    mock_aio_models = MagicMock()
    mock_aio_models.generate_content = AsyncMock(return_value=mock_response)

    mock_aio = MagicMock()
    mock_aio.models = mock_aio_models

    mock_client = MagicMock()
    mock_client.aio = mock_aio

    with patch("app.providers.gap_gemini.genai.Client", return_value=mock_client):
        provider = GeminiGapSynthesisProvider(api_key="test-key")
        result = await provider.synthesize_local_gap({"keyword": "plumber"})

    assert result["target_name"] == "Joe's Emergency Plumbing"
    assert result["action_plan"][0]["category"] == "reviews"
    mock_aio_models.generate_content.assert_awaited_once()


@pytest.mark.asyncio
async def test_gemini_gap_provider_raises_on_empty_response() -> None:
    mock_response = MagicMock()
    mock_response.text = ""

    mock_aio_models = MagicMock()
    mock_aio_models.generate_content = AsyncMock(return_value=mock_response)

    mock_client = MagicMock()
    mock_client.aio = MagicMock(models=mock_aio_models)

    with patch("app.providers.gap_gemini.genai.Client", return_value=mock_client):
        provider = GeminiGapSynthesisProvider(api_key="test-key")
        with pytest.raises(ValueError, match="empty response"):
            await provider.synthesize_local_gap({})


def test_gemini_provider_rejects_empty_api_key() -> None:
    with pytest.raises(ValueError, match="API key"):
        GeminiGapSynthesisProvider(api_key="  ")


@pytest.mark.integration
@pytest.mark.asyncio
async def test_gemini_live_local_gap_synthesis() -> None:
    import os

    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        pytest.skip("GEMINI_API_KEY not set")

    from app.synthesis.context import build_local_gap_context
    from app.providers.factory import get_maps_provider
    from app.providers.places_factory import get_places_provider
    from app.scrapers.competitor_enrichment import enrich_top_competitors
    from app.scrapers.grid_analysis import analyze_grid_report
    from app.scrapers.grid_scraper import run_grid_search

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
    context = build_local_gap_context(analysis, enrichment, target_profile)

    provider = GeminiGapSynthesisProvider(api_key=api_key)
    try:
        raw = await provider.synthesize_local_gap(context)
    except Exception as exc:
        pytest.skip(f"Gemini API unavailable: {exc}")

    synthesis = LocalGapSynthesisResult.model_validate(raw)
    assert synthesis.action_plan
    assert synthesis.summary
