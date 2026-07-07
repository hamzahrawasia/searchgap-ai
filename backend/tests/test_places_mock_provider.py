from pathlib import Path

import pytest

from app.providers.places_mock import MockPlacesProvider, default_places_fixture_path


@pytest.fixture
def fixture_path() -> Path:
    return default_places_fixture_path()


async def test_get_place_profile_returns_profile(fixture_path: Path) -> None:
    provider = MockPlacesProvider(fixture_path=fixture_path)
    profile = await provider.get_place_profile("ChIJace_plumbing")

    assert profile.place_id == "ChIJace_plumbing"
    assert profile.name == "Ace Plumbing & Heating"
    assert profile.rating == 4.8
    assert profile.review_count == 312
    assert profile.review_velocity_per_month == pytest.approx(18.5)


async def test_get_place_profile_returns_copy_not_shared_state(fixture_path: Path) -> None:
    provider = MockPlacesProvider(fixture_path=fixture_path)
    first = await provider.get_place_profile("ChIJace_plumbing")
    second = await provider.get_place_profile("ChIJace_plumbing")

    first.name = "Mutated"
    assert second.name == "Ace Plumbing & Heating"


async def test_missing_place_id_raises_key_error(fixture_path: Path) -> None:
    provider = MockPlacesProvider(fixture_path=fixture_path)
    with pytest.raises(KeyError, match="No mock Places profile"):
        await provider.get_place_profile("ChIJmissing")


def test_missing_fixture_raises_file_not_found() -> None:
    with pytest.raises(FileNotFoundError):
        MockPlacesProvider(fixture_path="/nonexistent/places.json")
