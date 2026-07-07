"""Google Places API (New) provider — live profile lookups."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

import httpx

from app.providers.places_models import PlaceProfile

PLACES_DETAILS_URL = "https://places.googleapis.com/v1/places/{place_id}"

# Fields used for local competitor gap analysis (.cursorrules competitor profile node).
DEFAULT_FIELD_MASK = ",".join(
    [
        "id",
        "displayName",
        "rating",
        "userRatingCount",
        "primaryType",
        "primaryTypeDisplayName",
        "types",
        "formattedAddress",
        "websiteUri",
        "nationalPhoneNumber",
        "googleMapsUri",
        "regularOpeningHours",
        "currentOpeningHours",
    ]
)

_GENERIC_TYPES = frozenset(
    {
        "establishment",
        "point_of_interest",
        "premise",
        "geocode",
    }
)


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


def _localized_text(value: Any) -> str | None:
    if isinstance(value, str):
        return _optional_str(value)
    if isinstance(value, dict):
        return _optional_str(value.get("text"))
    return None


def _normalize_categories(raw_types: Any) -> list[str]:
    if not isinstance(raw_types, list):
        return []
    categories: list[str] = []
    for item in raw_types:
        if not isinstance(item, str):
            continue
        normalized = item.replace("_", " ").strip()
        if not normalized or item in _GENERIC_TYPES:
            continue
        label = normalized.title()
        if label not in categories:
            categories.append(label)
    return categories


def _encode_place_id(place_id: str) -> str:
    """Encode place ID for URL path; preserve chars valid in Google place IDs."""
    return quote(place_id.strip(), safe="-_")


def _places_api_error_message(response: httpx.Response) -> str:
    try:
        payload = response.json()
        if isinstance(payload, dict):
            error = payload.get("error")
            if isinstance(error, dict) and error.get("message"):
                return str(error["message"])
    except Exception:
        pass
    return response.text[:300] or response.reason_phrase


def parse_google_places_response(payload: dict[str, Any], *, place_id: str) -> PlaceProfile:
    """Map Google Places API (New) JSON into a provider-agnostic PlaceProfile."""
    name = _localized_text(payload.get("displayName"))
    if not name:
        raise ValueError("Google Places response missing displayName")

    resolved_place_id = _optional_str(payload.get("id")) or place_id
    categories = _normalize_categories(payload.get("types"))
    primary_category = (
        _localized_text(payload.get("primaryTypeDisplayName"))
        or (
            _optional_str(payload.get("primaryType", "")).replace("_", " ").title()
            if payload.get("primaryType")
            else None
        )
        or (categories[0] if categories else None)
    )

    weekday_hours: list[str] = []
    regular_hours = payload.get("regularOpeningHours")
    if isinstance(regular_hours, dict):
        raw_descriptions = regular_hours.get("weekdayDescriptions")
        if isinstance(raw_descriptions, list):
            weekday_hours = [str(item) for item in raw_descriptions if str(item).strip()]

    is_open_now: bool | None = None
    current_hours = payload.get("currentOpeningHours")
    if isinstance(current_hours, dict) and "openNow" in current_hours:
        open_now = current_hours.get("openNow")
        if isinstance(open_now, bool):
            is_open_now = open_now

    return PlaceProfile(
        place_id=resolved_place_id,
        name=name,
        rating=_optional_float(payload.get("rating")),
        review_count=_optional_int(payload.get("userRatingCount")),
        primary_category=primary_category,
        categories=categories,
        address=_optional_str(payload.get("formattedAddress")),
        website=_optional_str(payload.get("websiteUri")),
        phone=_optional_str(payload.get("nationalPhoneNumber")),
        google_maps_uri=_optional_str(payload.get("googleMapsUri")),
        is_open_now=is_open_now,
        weekday_hours=weekday_hours,
        review_velocity_per_month=None,
    )


class GooglePlacesProvider:
    """PlacesProfileProvider backed by GET https://places.googleapis.com/v1/places/{id}."""

    def __init__(
        self,
        api_key: str,
        *,
        timeout_seconds: float = 30.0,
        field_mask: str = DEFAULT_FIELD_MASK,
    ) -> None:
        if not api_key.strip():
            raise ValueError("Google Maps API key must not be empty")
        self._api_key = api_key.strip()
        self._timeout = timeout_seconds
        self._field_mask = field_mask

    async def get_place_profile(self, place_id: str) -> PlaceProfile:
        if not place_id.strip():
            raise ValueError("place_id must not be empty")

        encoded_id = _encode_place_id(place_id)
        url = PLACES_DETAILS_URL.format(place_id=encoded_id)
        headers = {
            "X-Goog-Api-Key": self._api_key,
            "X-Goog-FieldMask": self._field_mask,
        }

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.get(url, headers=headers)
            if response.is_error:
                detail = _places_api_error_message(response)
                hint = ""
                if "API key not valid" in detail or "API_KEY_INVALID" in detail:
                    hint = (
                        " Check GOOGLE_MAPS_API_KEY in .env (should start with AIzaSy), "
                        "enable Places API (New) in Google Cloud, and restart the API server."
                    )
                raise ValueError(
                    f"Google Places API error ({response.status_code}) for "
                    f"place_id={place_id.strip()!r}: {detail}.{hint}"
                ) from None
            payload = response.json()

        if not isinstance(payload, dict):
            raise ValueError("Google Places response must be a JSON object")

        return parse_google_places_response(payload, place_id=place_id.strip())
