"""Provider-agnostic models for Google Places business profiles."""

from __future__ import annotations

from pydantic import BaseModel, Field


class PlaceProfile(BaseModel):
    """Enriched Google Business Profile data for one competitor."""

    place_id: str
    name: str
    rating: float | None = Field(default=None, ge=0, le=5)
    review_count: int | None = Field(default=None, ge=0)
    primary_category: str | None = Field(
        default=None,
        description="Primary business type, e.g. 'Plumber'",
    )
    categories: list[str] = Field(
        default_factory=list,
        description="All place types/categories returned by the provider",
    )
    address: str | None = None
    website: str | None = None
    phone: str | None = None
    google_maps_uri: str | None = None
    is_open_now: bool | None = None
    weekday_hours: list[str] = Field(
        default_factory=list,
        description="Human-readable hours, e.g. 'Monday: 9:00 AM – 5:00 PM'",
    )
    review_velocity_per_month: float | None = Field(
        default=None,
        ge=0,
        description=(
            "Estimated new reviews per month — mock fixtures only; "
            "Google Places API does not expose this directly"
        ),
    )
