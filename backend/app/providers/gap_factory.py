"""Select gap synthesis LLM provider from environment configuration."""

from __future__ import annotations

import os

from app.providers.gap_mock import MockGapSynthesisProvider, default_gap_fixture_path
from app.providers.gap_protocol import GapSynthesisProvider


def get_gap_synthesis_provider() -> GapSynthesisProvider:
    """
    GAP_SYNTHESIS_PROVIDER:
      - mock (default) — fixture JSON, no API calls
      - gemini — live Google Gemini API

    GEMINI_MODEL defaults to gemini-2.5-flash when using gemini.
    """
    name = os.environ.get("GAP_SYNTHESIS_PROVIDER", "mock").strip().lower()

    if name == "mock":
        fixture = os.environ.get("GAP_MOCK_FIXTURE")
        path = fixture if fixture else default_gap_fixture_path()
        return MockGapSynthesisProvider(fixture_path=path)

    if name == "gemini":
        from app.providers.gap_gemini import DEFAULT_GEMINI_MODEL, GeminiGapSynthesisProvider

        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required when GAP_SYNTHESIS_PROVIDER=gemini")
        model = os.environ.get("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip()
        return GeminiGapSynthesisProvider(api_key=api_key, model=model)

    raise ValueError(
        f"Unknown GAP_SYNTHESIS_PROVIDER={name!r}. Expected 'mock' or 'gemini'."
    )
