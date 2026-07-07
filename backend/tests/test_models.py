from app.providers.models import LocalListing, MapsSearchResult


def test_maps_search_result_finds_business_by_place_id() -> None:
    result = MapsSearchResult(
        keyword="plumber",
        origin_lat=40.7580,
        origin_lng=-73.9855,
        listings=[
            LocalListing(rank=1, title="Ace Plumbing", place_id="ChIJace"),
            LocalListing(rank=2, title="Quick Fix", place_id="ChIJquick"),
        ],
    )

    assert result.rank_for_business(place_id="ChIJquick") == 2
    assert result.rank_for_business(place_id="ChIJmissing") is None


def test_maps_search_result_finds_business_by_title() -> None:
    result = MapsSearchResult(
        keyword="plumber",
        origin_lat=40.7580,
        origin_lng=-73.9855,
        listings=[
            LocalListing(rank=1, title="Ace Plumbing", place_id="ChIJace"),
        ],
    )

    assert result.rank_for_business(title="ace plumbing") == 1


def test_local_listing_rejects_invalid_rank() -> None:
    try:
        LocalListing(rank=0, title="Invalid")
    except ValueError:
        pass
    else:
        raise AssertionError("Expected validation error for rank=0")
