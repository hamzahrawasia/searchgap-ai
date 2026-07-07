import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.providers.places_google import (
    GooglePlacesProvider,
    parse_google_places_response,
)

FIXTURES = Path(__file__).parent / "fixtures"


def test_parse_google_places_response_from_sample_fixture() -> None:
    payload = json.loads(
        (FIXTURES / "google_places_raw_sample.json").read_text(encoding="utf-8")
    )
    profile = parse_google_places_response(
        payload,
        place_id="ChIJUUz-yTZfwokRN04iUsw2xHE",
    )

    assert profile.place_id == "ChIJUUz-yTZfwokRN04iUsw2xHE"
    assert profile.name == "Astoria Plumbers"
    assert profile.rating == 4.7
    assert profile.review_count == 69
    assert profile.primary_category == "Plumber"
    assert "Plumber" in profile.categories
    assert "establishment" not in profile.categories
    assert profile.phone == "(646) 919-1074"
    assert profile.is_open_now is True
    assert profile.weekday_hours == [
        "Monday: Open 24 hours",
        "Tuesday: Open 24 hours",
    ]
    assert profile.review_velocity_per_month is None


def _mock_httpx_client(response: httpx.Response) -> AsyncMock:
    client = AsyncMock()
    client.__aenter__.return_value = client
    client.__aexit__.return_value = None
    client.get = AsyncMock(return_value=response)
    return client


@pytest.mark.asyncio
async def test_google_places_provider_calls_api_and_parses() -> None:
    payload = json.loads(
        (FIXTURES / "google_places_raw_sample.json").read_text(encoding="utf-8")
    )
    place_id = "ChIJUUz-yTZfwokRN04iUsw2xHE"
    request = httpx.Request(
        "GET",
        f"https://places.googleapis.com/v1/places/{place_id}",
    )
    mock_response = httpx.Response(200, json=payload, request=request)

    with patch(
        "app.providers.places_google.httpx.AsyncClient",
        return_value=_mock_httpx_client(mock_response),
    ):
        provider = GooglePlacesProvider(api_key="test-key")
        profile = await provider.get_place_profile(place_id)

    assert profile.name == "Astoria Plumbers"
    assert profile.review_count == 69


@pytest.mark.asyncio
async def test_google_places_provider_raises_on_http_error() -> None:
    request = httpx.Request("GET", "https://places.googleapis.com/v1/places/bad")
    mock_response = httpx.Response(403, json={"error": "Forbidden"}, request=request)

    with patch(
        "app.providers.places_google.httpx.AsyncClient",
        return_value=_mock_httpx_client(mock_response),
    ):
        provider = GooglePlacesProvider(api_key="bad-key")
        with pytest.raises(ValueError, match="Google Places API error"):
            await provider.get_place_profile("bad")


@pytest.mark.integration
@pytest.mark.asyncio
async def test_google_live_place_profile() -> None:
    """Optional live test — skipped unless GOOGLE_MAPS_API_KEY is set."""
    import os

    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    api_key = os.environ.get("GOOGLE_MAPS_API_KEY", "").strip()
    if not api_key:
        pytest.skip("GOOGLE_MAPS_API_KEY not set")

    provider = GooglePlacesProvider(api_key=api_key)
    try:
        profile = await provider.get_place_profile("ChIJUUz-yTZfwokRN04iUsw2xHE")
    except (httpx.HTTPStatusError, ValueError) as exc:
        pytest.skip(f"Google Places API unavailable: {exc}")
    assert profile.name
    assert profile.review_count is not None
