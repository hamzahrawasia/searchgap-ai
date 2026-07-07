"""Build a 3×3 (or N×N) coordinate grid around a business for Maps rank checks."""

from __future__ import annotations

import math
from typing import Literal

from pydantic import BaseModel, Field

# From .cursorrules: 1 km ≈ 0.009° latitude
DEGREES_LAT_PER_KM = 0.009

GridLabel = Literal[
    "NW",
    "N",
    "NE",
    "W",
    "C",
    "E",
    "SW",
    "S",
    "SE",
]

_LABELS_3X3: tuple[tuple[GridLabel, ...], ...] = (
    ("NW", "N", "NE"),
    ("W", "C", "E"),
    ("SW", "S", "SE"),
)


class GridCell(BaseModel):
    """One search origin on the local ranking grid."""

    row: int = Field(ge=0, description="Row index, 0 = north")
    col: int = Field(ge=0, description="Column index, 0 = west")
    label: str = Field(description="Compass label, e.g. C, NW, SE")
    lat: float
    lng: float
    is_center: bool = False


def _longitude_degrees_per_km(lat: float) -> float:
    """Km to degrees longitude at a given latitude (meridians converge toward poles)."""
    cos_lat = math.cos(math.radians(lat))
    # Avoid division by zero at the poles; 3×3 local grids are not used there in practice.
    if abs(cos_lat) < 1e-6:
        return DEGREES_LAT_PER_KM
    return DEGREES_LAT_PER_KM / cos_lat


def build_grid_coordinates(
    center_lat: float,
    center_lng: float,
    *,
    spacing_km: float = 1.0,
    size: int = 3,
) -> list[GridCell]:
    """
    Build an N×N grid of lat/lng points centered on the business.

    Row 0 is north (+lat); column 0 is west (-lng). The center cell sits on
    ``(center_lat, center_lng)`` when ``size`` is odd (default 3×3).

    Spacing uses ~0.009° per km for latitude (.cursorrules); longitude is
    scaled by ``1 / cos(lat)`` so cells are roughly square on the map.
    """
    if size < 1 or size % 2 == 0:
        raise ValueError("size must be a positive odd integer (default 3)")
    if spacing_km <= 0:
        raise ValueError("spacing_km must be positive")

    half = size // 2
    lng_deg_per_km = _longitude_degrees_per_km(center_lat)
    cells: list[GridCell] = []

    for row in range(size):
        for col in range(size):
            row_offset_km = (half - row) * spacing_km
            col_offset_km = (col - half) * spacing_km

            lat = center_lat + row_offset_km * DEGREES_LAT_PER_KM
            lng = center_lng + col_offset_km * lng_deg_per_km
            is_center = row == half and col == half

            if size == 3:
                label: str = _LABELS_3X3[row][col]
            else:
                label = "C" if is_center else f"r{row}c{col}"

            cells.append(
                GridCell(
                    row=row,
                    col=col,
                    label=label,
                    lat=lat,
                    lng=lng,
                    is_center=is_center,
                )
            )

    return cells
