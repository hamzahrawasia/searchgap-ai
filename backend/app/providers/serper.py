"""Serper.dev Maps provider — live API calls (use MAPS_SEARCH_PROVIDER=serper)."""

from __future__ import annotations

from typing import Any

import httpx

from app.providers.models import LocalListing, MapsSearchResult

SERPER_MAPS_URL = "https://google.serper.dev/maps"


def format_ll(lat: float, lng: float, zoom: int) -> str:
    """Serper/Google Maps location string: @latitude,longitude,zoomz."""
    return f"@{lat:.6f},{lng:.6f},{zoom}z"


def _optional_str(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _optional_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _optional_int(value: Any) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def parse_serper_maps_response(
    payload: dict[str, Any],
    *,
    keyword: str,
    origin_lat: float,
    origin_lng: float,
    zoom: int,
) -> MapsSearchResult:
    """
    Map Serper Maps JSON into provider-agnostic models.

    Serper returns a top-level ``places`` array; field names are camelCase.
    """
    raw_places = payload.get("places")
    if not isinstance(raw_places, list):
        raw_places = []

    listings: list[LocalListing] = []
    for index, place in enumerate(raw_places):
        if not isinstance(place, dict):
            continue

        title = place.get("title")
        if not isinstance(title, str) or not title.strip():
            continue

        rank = _optional_int(place.get("position"))
        if rank is None or rank < 1:
            rank = index + 1

        listings.append(
            LocalListing(
                rank=rank,
                title=title.strip(),
                place_id=_optional_str(place.get("placeId")),
                rating=_optional_float(place.get("rating")),
                review_count=_optional_int(place.get("ratingCount")),
                address=_optional_str(place.get("address")),
                lat=_optional_float(place.get("latitude")),
                lng=_optional_float(place.get("longitude")),
                category=_optional_str(place.get("type")),
                website=_optional_str(place.get("website")),
                phone=_optional_str(place.get("phoneNumber")),
            )
        )

    return MapsSearchResult(
        keyword=keyword,
        origin_lat=origin_lat,
        origin_lng=origin_lng,
        zoom=zoom,
        listings=listings,
    )


class SerperMapsProvider:
    """MapsSearchProvider backed by POST https://google.serper.dev/maps."""

    def __init__(self, api_key: str, *, timeout_seconds: float = 30.0) -> None:
        if not api_key.strip():
            raise ValueError("Serper API key must not be empty")
        self._api_key = api_key.strip()
        self._timeout = timeout_seconds

    async def search_maps(
        self,
        keyword: str,
        lat: float,
        lng: float,
        *,
        zoom: int = 14,
    ) -> MapsSearchResult:
        body = {"q": keyword, "ll": format_ll(lat, lng, zoom)}
        headers = {
            "X-API-KEY": self._api_key,
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            try:
                response = await client.post(
                    SERPER_MAPS_URL,
                    headers=headers,
                    json=body,
                )
                response.raise_for_status()
            except httpx.HTTPStatusError as exc:
                from app.exceptions import httpx_error_to_external

                raise httpx_error_to_external(exc, service="serper") from exc
            payload = response.json()

        if not isinstance(payload, dict):
            raise ValueError("Serper Maps response must be a JSON object")

        return parse_serper_maps_response(
            payload,
            keyword=keyword,
            origin_lat=lat,
            origin_lng=lng,
            zoom=zoom,
        )
