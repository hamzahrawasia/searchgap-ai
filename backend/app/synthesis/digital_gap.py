"""Orchestrate Digital Mode gap synthesis from SERP + crawl context."""

from __future__ import annotations

from app.providers.gap_protocol import GapSynthesisProvider
from app.scrapers.serp_models import PageCrawlReport, SerpSearchReport
from app.synthesis.digital_context import build_digital_gap_context
from app.synthesis.digital_serializer import GapSerializationError, serialize_digital_gap_payload
from app.synthesis.models import DigitalGapSynthesisResult


async def synthesize_digital_gap(
    serp_report: SerpSearchReport,
    crawl_report: PageCrawlReport,
    provider: GapSynthesisProvider,
    *,
    scraped_content_dump: str | None = None,
    max_attempts: int = 2,
) -> DigitalGapSynthesisResult:
    """Compare target page content to competitors and return an action plan."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")

    context = build_digital_gap_context(
        serp_report,
        crawl_report,
        scraped_content_dump=scraped_content_dump,
    )
    last_error: GapSerializationError | None = None
    for _ in range(max_attempts):
        raw = await provider.synthesize_digital_gap(context)
        try:
            return serialize_digital_gap_payload(raw, audit_context=context)
        except GapSerializationError as exc:
            last_error = exc

    raise last_error or GapSerializationError("Digital gap synthesis failed")
