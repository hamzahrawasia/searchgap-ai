"""FastAPI dependencies for provider injection."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Request

from app.providers.crawler_factory import get_page_crawler_provider
from app.providers.crawler_protocol import PageCrawlerProvider
from app.providers.factory import get_maps_provider
from app.providers.gap_factory import get_gap_synthesis_provider
from app.providers.gap_protocol import GapSynthesisProvider
from app.providers.organic_factory import get_organic_search_provider
from app.providers.organic_protocol import OrganicSearchProvider
from app.providers.places_factory import get_places_provider
from app.providers.places_protocol import PlacesProfileProvider
from app.providers.protocol import MapsSearchProvider


def get_request_maps_provider(request: Request) -> MapsSearchProvider:
    return request.app.state.maps_provider


def get_request_places_provider(request: Request) -> PlacesProfileProvider:
    return request.app.state.places_provider


def get_request_gap_provider(request: Request) -> GapSynthesisProvider:
    return request.app.state.gap_provider


def get_request_organic_provider(request: Request) -> OrganicSearchProvider:
    return request.app.state.organic_provider


def get_request_crawler_provider(request: Request) -> PageCrawlerProvider:
    return request.app.state.crawler_provider


MapsProviderDep = Annotated[MapsSearchProvider, Depends(get_request_maps_provider)]
PlacesProviderDep = Annotated[PlacesProfileProvider, Depends(get_request_places_provider)]
GapProviderDep = Annotated[GapSynthesisProvider, Depends(get_request_gap_provider)]
OrganicProviderDep = Annotated[OrganicSearchProvider, Depends(get_request_organic_provider)]
CrawlerProviderDep = Annotated[PageCrawlerProvider, Depends(get_request_crawler_provider)]
