import httpx
import pytest

from app.exceptions import ExternalServiceError
from app.providers.serper_organic import SerperOrganicProvider, parse_serper_organic_response


def test_parse_serper_organic_response_dedupes_domains() -> None:
    payload = {
        "organic": [
            {"position": 1, "title": "A", "link": "https://example.com/page1", "snippet": "a"},
            {"position": 2, "title": "A dup", "link": "https://www.example.com/page2", "snippet": "b"},
            {"position": 3, "title": "B", "link": "https://other.com", "snippet": "c"},
        ]
    }
    listings = parse_serper_organic_response(payload, keyword="test", num=10)
    assert len(listings) == 2
    assert listings[0].domain == "example.com"
    assert listings[1].domain == "other.com"


@pytest.mark.asyncio
async def test_serper_organic_provider_raises_external_service_error() -> None:
    from unittest.mock import AsyncMock, patch

    mock_response = httpx.Response(
        403,
        json={"message": "Forbidden"},
        request=httpx.Request("POST", "https://google.serper.dev/search"),
    )

    async def mock_post(*args, **kwargs):
        raise httpx.HTTPStatusError("error", request=mock_response.request, response=mock_response)

    with patch("app.providers.serper_organic.httpx.AsyncClient") as mock_client:
        instance = mock_client.return_value.__aenter__.return_value
        instance.post = AsyncMock(side_effect=mock_post)
        provider = SerperOrganicProvider(api_key="bad-key")
        with pytest.raises(ExternalServiceError) as exc_info:
            await provider.search_organic("crm software")
        assert exc_info.value.service == "serper"
