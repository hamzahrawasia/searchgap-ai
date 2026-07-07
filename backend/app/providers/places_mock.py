from __future__ import annotations

import json
from pathlib import Path

from app.providers.places_models import PlaceProfile


def default_places_fixture_path() -> Path:
    return (
        Path(__file__).resolve().parent.parent.parent
        / "tests"
        / "fixtures"
        / "places_plumber_manhattan.json"
    )


class MockPlacesProvider:
    """PlacesProfileProvider that loads profiles from a JSON fixture file."""

    def __init__(self, fixture_path: Path | str | None = None) -> None:
        path = Path(fixture_path) if fixture_path is not None else default_places_fixture_path()
        if not path.is_file():
            raise FileNotFoundError(f"Places mock fixture not found: {path}")
        self._fixture_path = path
        self._profiles = self._load_profiles(path)

    @staticmethod
    def _load_profiles(path: Path) -> dict[str, PlaceProfile]:
        data = json.loads(path.read_text(encoding="utf-8"))
        raw_profiles = data.get("profiles")
        if not isinstance(raw_profiles, list) or not raw_profiles:
            raise ValueError(f"Fixture must contain a non-empty 'profiles' array: {path}")

        profiles: dict[str, PlaceProfile] = {}
        for item in raw_profiles:
            profile = PlaceProfile.model_validate(item)
            profiles[profile.place_id] = profile
        return profiles

    async def get_place_profile(self, place_id: str) -> PlaceProfile:
        profile = self._profiles.get(place_id)
        if profile is None:
            raise KeyError(f"No mock Places profile for place_id={place_id!r}")
        return profile.model_copy()
