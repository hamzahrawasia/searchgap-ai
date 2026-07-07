from pathlib import Path

import pytest

from app.providers.gap_mock import MockGapSynthesisProvider, default_gap_fixture_path


@pytest.fixture
def fixture_path() -> Path:
    return default_gap_fixture_path()


async def test_mock_gap_synthesis_returns_fixture(fixture_path: Path) -> None:
    provider = MockGapSynthesisProvider(fixture_path=fixture_path)
    result = await provider.synthesize_local_gap({"keyword": "plumber"})

    assert result["keyword"] == "plumber"
    assert result["target_name"] == "Joe's Emergency Plumbing"
    assert len(result["action_plan"]) >= 1
    assert result["action_plan"][0]["priority"] in {"high", "medium", "low"}


async def test_mock_gap_synthesis_returns_copy(fixture_path: Path) -> None:
    provider = MockGapSynthesisProvider(fixture_path=fixture_path)
    first = await provider.synthesize_local_gap({})
    second = await provider.synthesize_local_gap({})

    first["keyword"] = "mutated"
    assert second["keyword"] == "plumber"


def test_missing_gap_fixture_raises_file_not_found() -> None:
    with pytest.raises(FileNotFoundError):
        MockGapSynthesisProvider(fixture_path="/nonexistent/gap.json")
