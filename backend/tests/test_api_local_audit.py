import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.providers.factory import get_maps_provider
from app.providers.gap_factory import get_gap_synthesis_provider
from app.providers.places_factory import get_places_provider


@pytest.fixture
def client() -> TestClient:
    app = create_app()
    app.state.maps_provider = get_maps_provider()
    app.state.places_provider = get_places_provider()
    app.state.gap_provider = get_gap_synthesis_provider()
    from app.providers.crawler_factory import get_page_crawler_provider
    from app.providers.organic_factory import get_organic_search_provider

    app.state.organic_provider = get_organic_search_provider()
    app.state.crawler_provider = get_page_crawler_provider()
    return TestClient(app)


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_post_local_audit_success(client: TestClient) -> None:
    response = client.post(
        "/audit/local",
        json={
            "keyword": "plumber",
            "center_lat": 40.7580,
            "center_lng": -73.9855,
            "target_place_id": "ChIJjoes_plumbing",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["grid_report"]["keyword"] == "plumber"
    assert payload["analysis"]["target"]["ranked_cells"] == 9
    assert payload["target_profile"]["place_id"] == "ChIJjoes_plumbing"
    assert payload["final_action_plan"]
    assert payload["synthesis"]["summary"]


def test_post_local_audit_validation_error(client: TestClient) -> None:
    response = client.post(
        "/audit/local",
        json={
            "keyword": "",
            "center_lat": 40.7580,
            "center_lng": -73.9855,
            "target_place_id": "ChIJjoes_plumbing",
        },
    )
    assert response.status_code == 422


def test_post_local_audit_missing_body_field(client: TestClient) -> None:
    response = client.post(
        "/audit/local",
        json={
            "keyword": "plumber",
            "center_lat": 40.7580,
            "center_lng": -73.9855,
        },
    )
    assert response.status_code == 422


def test_external_service_error_handler(client: TestClient) -> None:
    from app.exceptions import ExternalServiceError
    from app.main import create_app

    app = create_app()

    @app.get("/test-external-error")
    async def _raise_external() -> None:
        raise ExternalServiceError(
            "Gemini API quota exhausted.",
            status_code=429,
            service="gemini",
        )

    test_client = TestClient(app)
    response = test_client.get("/test-external-error")
    assert response.status_code == 429
    body = response.json()
    assert body["detail"] == "Gemini API quota exhausted."
    assert body["service"] == "gemini"
