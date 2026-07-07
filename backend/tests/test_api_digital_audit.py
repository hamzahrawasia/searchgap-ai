import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.providers.crawler_factory import get_page_crawler_provider
from app.providers.factory import get_maps_provider
from app.providers.gap_factory import get_gap_synthesis_provider
from app.providers.organic_factory import get_organic_search_provider
from app.providers.places_factory import get_places_provider


@pytest.fixture
def client() -> TestClient:
    app = create_app()
    app.state.maps_provider = get_maps_provider()
    app.state.places_provider = get_places_provider()
    app.state.gap_provider = get_gap_synthesis_provider()
    app.state.organic_provider = get_organic_search_provider()
    app.state.crawler_provider = get_page_crawler_provider()
    return TestClient(app)


def test_post_digital_audit_success(client: TestClient) -> None:
    response = client.post(
        "/audit/digital",
        json={
            "keyword": "project management software",
            "target_url": "https://taskflow.example.com",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["serp_report"]["keyword"] == "project management software"
    assert payload["serp_report"]["target_serp_position"] == 3
    assert payload["crawl_report"]["target"]["url"] == "https://taskflow.example.com"
    assert payload["final_action_plan"]
    assert payload["synthesis"]["summary"]


def test_post_digital_audit_validation_error(client: TestClient) -> None:
    response = client.post(
        "/audit/digital",
        json={
            "keyword": "",
            "target_url": "https://taskflow.example.com",
        },
    )
    assert response.status_code == 422
