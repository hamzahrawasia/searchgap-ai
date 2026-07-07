"""Provider-agnostic domain models for Google Maps local search results.

These models describe *our* view of a Maps ranking response. Serper (and any
future provider) maps raw API JSON into these types — nothing upstream should
 depend on vendor field names.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class LocalListing(BaseModel):
    """One business appearing in a Google Maps local pack at a grid coordinate."""

    rank: int = Field(ge=1, description="1-based position in the local results list")
    title: str
    place_id: str | None = Field(
        default=None,
        description="Google Place ID — used to match the same business across grid cells",
    )
    rating: float | None = Field(default=None, ge=0, le=5)
    review_count: int | None = Field(default=None, ge=0)
    address: str | None = None
    lat: float | None = Field(default=None, description="Listing latitude")
    lng: float | None = Field(default=None, description="Listing longitude")
    category: str | None = Field(
        default=None,
        description="Primary business category, e.g. 'Plumber' or 'Coffee shop'",
    )
    website: str | None = None
    phone: str | None = None


class MapsSearchResult(BaseModel):
    """Normalized result of one geospatial Maps search at a single origin point."""

    keyword: str = Field(description="Search query, e.g. 'emergency plumber'")
    origin_lat: float = Field(description="Latitude the search was run from")
    origin_lng: float = Field(description="Longitude the search was run from")
    zoom: int = Field(default=14, ge=3, le=21, description="Map zoom level used")
    listings: list[LocalListing] = Field(default_factory=list)

    def find_by_place_id(self, place_id: str) -> LocalListing | None:
        """Return the listing matching ``place_id``, or ``None`` if not ranked."""
        for listing in self.listings:
            if listing.place_id == place_id:
                return listing
        return None

    def find_by_title(self, title: str) -> LocalListing | None:
        """Case-insensitive exact title match — useful before place_id is known."""
        normalized = title.casefold().strip()
        for listing in self.listings:
            if listing.title.casefold().strip() == normalized:
                return listing
        return None

    def rank_for_business(
        self,
        *,
        place_id: str | None = None,
        title: str | None = None,
    ) -> int | None:
        """Return the rank of a target business, preferring place_id over title."""
        if place_id:
            listing = self.find_by_place_id(place_id)
            if listing:
                return listing.rank
        if title:
            listing = self.find_by_title(title)
            if listing:
                return listing.rank
        return None
