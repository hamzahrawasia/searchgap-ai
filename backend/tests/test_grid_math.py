import math

import pytest

from app.scrapers.grid import DEGREES_LAT_PER_KM, GridCell, build_grid_coordinates


def test_build_grid_returns_nine_cells() -> None:
    cells = build_grid_coordinates(40.7580, -73.9855)
    assert len(cells) == 9
    assert all(isinstance(cell, GridCell) for cell in cells)


def test_center_cell_matches_business_coordinates() -> None:
    center_lat, center_lng = 40.7580, -73.9855
    cells = build_grid_coordinates(center_lat, center_lng)

    center = next(cell for cell in cells if cell.is_center)
    assert center.label == "C"
    assert center.row == 1 and center.col == 1
    assert center.lat == pytest.approx(center_lat)
    assert center.lng == pytest.approx(center_lng)


def test_compass_labels_for_3x3_grid() -> None:
    cells = build_grid_coordinates(0.0, 0.0)
    labels = {(cell.row, cell.col): cell.label for cell in cells}

    assert labels[(0, 0)] == "NW"
    assert labels[(0, 1)] == "N"
    assert labels[(1, 1)] == "C"
    assert labels[(2, 2)] == "SE"


def test_north_east_and_south_west_offsets_from_center() -> None:
    center_lat, center_lng = 40.0, -74.0
    spacing_km = 1.0
    cells = build_grid_coordinates(center_lat, center_lng, spacing_km=spacing_km)
    by_label = {cell.label: cell for cell in cells}

    north = by_label["N"]
    east = by_label["E"]
    south = by_label["S"]
    west = by_label["W"]
    center = by_label["C"]

    assert north.lat > center.lat
    assert south.lat < center.lat
    assert east.lng > center.lng
    assert west.lng < center.lng

    assert north.lat - center.lat == pytest.approx(spacing_km * DEGREES_LAT_PER_KM)
    assert center.lat - south.lat == pytest.approx(spacing_km * DEGREES_LAT_PER_KM)

    lng_deg_per_km = DEGREES_LAT_PER_KM / math.cos(math.radians(center_lat))
    assert east.lng - center.lng == pytest.approx(spacing_km * lng_deg_per_km)
    assert center.lng - west.lng == pytest.approx(spacing_km * lng_deg_per_km)


def test_spacing_km_scales_offsets() -> None:
    one_km = build_grid_coordinates(40.0, -74.0, spacing_km=1.0)
    two_km = build_grid_coordinates(40.0, -74.0, spacing_km=2.0)

    north_1 = next(c for c in one_km if c.label == "N")
    north_2 = next(c for c in two_km if c.label == "N")
    center_1 = next(c for c in one_km if c.is_center)

    assert north_2.lat - center_1.lat == pytest.approx(2 * (north_1.lat - center_1.lat))


def test_even_grid_size_raises() -> None:
    with pytest.raises(ValueError, match="odd integer"):
        build_grid_coordinates(40.0, -74.0, size=4)


def test_invalid_spacing_raises() -> None:
    with pytest.raises(ValueError, match="spacing_km"):
        build_grid_coordinates(40.0, -74.0, spacing_km=0)
