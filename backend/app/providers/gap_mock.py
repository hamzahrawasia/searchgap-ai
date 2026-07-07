from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def default_gap_fixture_path() -> Path:
    return (
        Path(__file__).resolve().parent.parent.parent
        / "tests"
        / "fixtures"
        / "local_gap_plumber_manhattan.json"
    )


def default_digital_gap_fixture_path() -> Path:
    return (
        Path(__file__).resolve().parent.parent.parent
        / "tests"
        / "fixtures"
        / "digital_gap_project_management.json"
    )


class MockGapSynthesisProvider:
    """GapSynthesisProvider that returns a canned synthesis JSON fixture."""

    def __init__(self, fixture_path: Path | str | None = None) -> None:
        path = Path(fixture_path) if fixture_path is not None else default_gap_fixture_path()
        if not path.is_file():
            raise FileNotFoundError(f"Gap synthesis mock fixture not found: {path}")
        self._fixture_path = path
        self._payload = self._load_payload(path)
        digital_path = default_digital_gap_fixture_path()
        self._digital_payload = (
            self._load_payload(digital_path) if digital_path.is_file() else self._payload
        )

    @staticmethod
    def _load_payload(path: Path) -> dict[str, Any]:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"Gap fixture must be a JSON object: {path}")
        return data

    async def synthesize_local_gap(self, context: dict[str, Any]) -> dict[str, Any]:
        del context  # static fixture for offline tests; live Gemini uses context
        return dict(self._payload)

    async def synthesize_digital_gap(self, context: dict[str, Any]) -> dict[str, Any]:
        del context
        return dict(self._digital_payload)
