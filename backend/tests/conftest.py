"""Shared pytest fixtures — isolate tests from developer .env live provider settings."""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def force_mock_providers(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MAPS_SEARCH_PROVIDER", "mock")
    monkeypatch.setenv("PLACES_PROVIDER", "mock")
    monkeypatch.setenv("GAP_SYNTHESIS_PROVIDER", "mock")
    monkeypatch.setenv("ORGANIC_SEARCH_PROVIDER", "mock")
    monkeypatch.setenv("PAGE_CRAWLER_PROVIDER", "mock")
