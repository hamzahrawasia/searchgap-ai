"""Tests for external API error mapping."""

from __future__ import annotations

import httpx
import pytest
from google.genai.errors import ClientError

from app.exceptions import ExternalServiceError, gemini_error_to_external, httpx_error_to_external


def _httpx_error(status: int, body: str = "") -> httpx.HTTPStatusError:
    request = httpx.Request("POST", "https://example.com")
    response = httpx.Response(status, text=body, request=request)
    return httpx.HTTPStatusError("error", request=request, response=response)


def test_httpx_401_maps_to_friendly_message() -> None:
    exc = httpx_error_to_external(_httpx_error(401), service="serper")
    assert isinstance(exc, ExternalServiceError)
    assert exc.status_code == 502
    assert exc.service == "serper"
    assert "API key" in exc.message


def test_httpx_429_maps_to_429() -> None:
    exc = httpx_error_to_external(_httpx_error(429), service="serper")
    assert exc.status_code == 429
    assert "rate limit" in exc.message.lower()


def test_gemini_429_quota_message() -> None:
    err = ClientError(
        429,
        {"error": {"code": 429, "message": "RESOURCE_EXHAUSTED", "status": "RESOURCE_EXHAUSTED"}},
        None,
    )
    exc = gemini_error_to_external(err)
    assert exc.status_code == 429
    assert exc.service == "gemini"
    assert "quota" in exc.message.lower()
    assert "GAP_SYNTHESIS_PROVIDER=mock" in exc.message


def test_gemini_invalid_key_message() -> None:
    err = ClientError(
        400,
        {"error": {"message": "API key not valid. Please pass a valid API key."}},
        None,
    )
    exc = gemini_error_to_external(err)
    assert "GEMINI_API_KEY" in exc.message
