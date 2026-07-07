from pathlib import Path

import pytest

from app.providers.factory import get_maps_provider
from app.providers.mock import MockMapsProvider, default_fixture_path


@pytest.fixture
def fixture_path() -> Path:
    return default_fixture_path()


@pytest.mark.asyncio
async def test_search_maps_returns_maps_search_result(fixture_path: Path) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)
    result = await provider.search_maps("emergency plumber", 40.7580, -73.9855)

    assert result.keyword == "emergency plumber"
    assert result.origin_lat == 40.7580
    assert result.origin_lng == -73.9855
    assert result.zoom == 14
    assert len(result.listings) == 5


@pytest.mark.asyncio
async def test_search_maps_uses_passed_coordinates_not_fixture_defaults(
    fixture_path: Path,
) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)
    result = await provider.search_maps("plumber", 41.0, -74.0, zoom=16)

    assert result.origin_lat == 41.0
    assert result.origin_lng == -74.0
    assert result.zoom == 16


@pytest.mark.asyncio
async def test_rank_for_business_from_mock_data(fixture_path: Path) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)
    result = await provider.search_maps("plumber", 40.7580, -73.9855)

    assert result.rank_for_business(place_id="ChIJjoes_plumbing") == 2
    assert result.rank_for_business(title="Joe's Emergency Plumbing") == 2
    assert result.rank_for_business(place_id="ChIJnonexistent") is None


@pytest.mark.asyncio
async def test_search_maps_returns_copies_not_shared_mutable_listings(
    fixture_path: Path,
) -> None:
    provider = MockMapsProvider(fixture_path=fixture_path)
    first = await provider.search_maps("plumber", 40.0, -73.0)
    second = await provider.search_maps("plumber", 40.1, -73.1)

    first.listings[0].title = "Mutated"
    assert second.listings[0].title == "Ace Plumbing & Heating"


def test_missing_fixture_raises_file_not_found() -> None:
    with pytest.raises(FileNotFoundError):
        MockMapsProvider(fixture_path="/nonexistent/fixture.json")


def test_factory_defaults_to_mock_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MAPS_SEARCH_PROVIDER", raising=False)
    provider = get_maps_provider()
    assert isinstance(provider, MockMapsProvider)


def test_factory_unknown_provider_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MAPS_SEARCH_PROVIDER", "invalid")
    with pytest.raises(ValueError, match="Unknown MAPS_SEARCH_PROVIDER"):
        get_maps_provider()
