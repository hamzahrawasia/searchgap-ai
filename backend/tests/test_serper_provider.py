import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from app.providers.serper import (
    SerperMapsProvider,
    format_ll,
    parse_serper_maps_response,
)

FIXTURES = Path(__file__).parent / "fixtures"


def test_format_ll() -> None:
    assert format_ll(40.7580, -73.9855, 14) == "@40.758000,-73.985500,14z"


def test_parse_serper_maps_response_from_sample_fixture() -> None:
    payload = json.loads(
        (FIXTURES / "serper_maps_raw_sample.json").read_text(encoding="utf-8")
    )
    result = parse_serper_maps_response(
        payload,
        keyword="plumber",
        origin_lat=40.7580,
        origin_lng=-73.9855,
        zoom=14,
    )

    assert result.keyword == "plumber"
    assert result.origin_lat == 40.7580
    assert len(result.listings) == 1
    listing = result.listings[0]
    assert listing.rank == 1
    assert listing.title == "Astoria Plumbers"
    assert listing.place_id == "ChIJUUz-yTZfwokRN04iUsw2xHE"
    assert listing.rating == 4.7
    assert listing.review_count == 69
    assert listing.category == "Plumber"
    assert listing.phone == "(646) 919-1074"


def test_parse_serper_maps_response_assigns_rank_when_position_missing() -> None:
    payload = {
        "places": [
            {"title": "First"},
            {"title": "Second", "position": 2},
        ]
    }
    result = parse_serper_maps_response(
        payload,
        keyword="test",
        origin_lat=0.0,
        origin_lng=0.0,
        zoom=14,
    )
    assert [listing.rank for listing in result.listings] == [1, 2]


def _mock_httpx_client(response: httpx.Response) -> AsyncMock:
    client = AsyncMock()
    client.__aenter__.return_value = client
    client.__aexit__.return_value = None
    client.post = AsyncMock(return_value=response)
    return client


@pytest.mark.asyncio
async def test_serper_maps_provider_calls_api_and_parses() -> None:
    payload = json.loads(
        (FIXTURES / "serper_maps_raw_sample.json").read_text(encoding="utf-8")
    )
    request = httpx.Request("POST", "https://google.serper.dev/maps")
    mock_response = httpx.Response(200, json=payload, request=request)

    with patch(
        "app.providers.serper.httpx.AsyncClient",
        return_value=_mock_httpx_client(mock_response),
    ):
        provider = SerperMapsProvider(api_key="test-key")
        result = await provider.search_maps("plumber", 40.7580, -73.9855)

    assert result.listings[0].title == "Astoria Plumbers"
    assert result.origin_lng == -73.9855


@pytest.mark.asyncio
async def test_serper_maps_provider_raises_on_http_error() -> None:
    from app.exceptions import ExternalServiceError

    mock_response = httpx.Response(
        403,
        json={"message": "Forbidden"},
        request=httpx.Request("POST", "https://google.serper.dev/maps"),
    )

    with patch(
        "app.providers.serper.httpx.AsyncClient",
        return_value=_mock_httpx_client(mock_response),
    ):
        provider = SerperMapsProvider(api_key="bad-key")
        with pytest.raises(ExternalServiceError) as exc_info:
            await provider.search_maps("plumber", 40.7580, -73.9855)
        assert exc_info.value.status_code == 502
        assert exc_info.value.service == "serper"
        assert "403" in exc_info.value.message


@pytest.mark.integration
@pytest.mark.asyncio
async def test_serper_live_maps_search() -> None:
    """Optional live test — skipped unless SERPER_API_KEY is set."""
    import os

    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    api_key = os.environ.get("SERPER_API_KEY", "").strip()
    if not api_key:
        pytest.skip("SERPER_API_KEY not set")

    provider = SerperMapsProvider(api_key=api_key)
    result = await provider.search_maps("plumber", 40.7580, -73.9855)
    assert len(result.listings) >= 1
    assert result.listings[0].title
