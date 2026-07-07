"""Serper.dev organic search provider — POST https://google.serper.dev/search."""

from __future__ import annotations

from typing import Any

import httpx

from app.scrapers.serp_models import SerpListing
from app.scrapers.url_utils import extract_domain, normalize_url

SERPER_SEARCH_URL = "https://google.serper.dev/search"


def parse_serper_organic_response(
    payload: dict[str, Any],
    *,
    keyword: str,
    num: int,
) -> list[SerpListing]:
    organic = payload.get("organic")
    if not isinstance(organic, list):
        return []

    listings: list[SerpListing] = []
    seen_domains: set[str] = set()

    for index, item in enumerate(organic):
        if not isinstance(item, dict):
            continue
        if len(listings) >= num:
            break

        url = item.get("link") or item.get("url") or ""
        url_text = str(url).strip()
        if not url_text:
            continue

        normalized_url = normalize_url(url_text)
        domain = extract_domain(normalized_url)
        if domain and domain in seen_domains:
            continue
        if domain:
            seen_domains.add(domain)

        rank = item.get("position")
        if not isinstance(rank, int):
            rank = index + 1

        title = str(item.get("title") or "").strip() or domain or normalized_url
        snippet = str(item.get("snippet") or "").strip()

        listings.append(
            SerpListing(
                rank=rank,
                title=title,
                url=normalized_url,
                snippet=snippet,
                domain=domain,
            )
        )

    return listings


class SerperOrganicProvider:
    """OrganicSearchProvider backed by Serper Google Search API."""

    def __init__(self, api_key: str, *, timeout_seconds: float = 30.0) -> None:
        if not api_key.strip():
            raise ValueError("Serper API key must not be empty")
        self._api_key = api_key.strip()
        self._timeout = timeout_seconds

    async def search_organic(self, keyword: str, *, num: int = 10) -> list[SerpListing]:
        body = {"q": keyword, "num": num}
        headers = {
            "X-API-KEY": self._api_key,
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            try:
                response = await client.post(
                    SERPER_SEARCH_URL,
                    headers=headers,
                    json=body,
                )
                response.raise_for_status()
            except httpx.HTTPStatusError as exc:
                from app.exceptions import httpx_error_to_external

                raise httpx_error_to_external(exc, service="serper") from exc
            payload = response.json()

        if not isinstance(payload, dict):
            raise ValueError("Serper Search response must be a JSON object")

        return parse_serper_organic_response(payload, keyword=keyword, num=num)
