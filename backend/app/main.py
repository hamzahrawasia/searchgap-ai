"""FastAPI application entry point."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.exceptions import ExternalServiceError
from app.providers.crawler_factory import get_page_crawler_provider
from app.providers.factory import get_maps_provider
from app.providers.gap_factory import get_gap_synthesis_provider
from app.providers.organic_factory import get_organic_search_provider
from app.providers.places_factory import get_places_provider
from app.synthesis.serializer import GapSerializationError

_REPO_ROOT = Path(__file__).resolve().parents[2]


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_dotenv(_REPO_ROOT / ".env")
    app.state.maps_provider = get_maps_provider()
    app.state.places_provider = get_places_provider()
    app.state.gap_provider = get_gap_synthesis_provider()
    app.state.organic_provider = get_organic_search_provider()
    app.state.crawler_provider = get_page_crawler_provider()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="SearchGap AI",
        description="Local & Digital SEO audit pipelines",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(ValueError)
    async def value_error_handler(_request: Request, exc: ValueError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @app.exception_handler(ExternalServiceError)
    async def external_service_error_handler(
        _request: Request,
        exc: ExternalServiceError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message, "service": exc.service},
        )

    @app.exception_handler(GapSerializationError)
    async def gap_serialization_error_handler(
        _request: Request,
        exc: GapSerializationError,
    ) -> JSONResponse:
        return JSONResponse(status_code=502, content={"detail": str(exc)})

    app.include_router(api_router)
    return app


app = create_app()
