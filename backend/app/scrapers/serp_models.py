"""Pydantic models for organic SERP search and page crawl results."""

from __future__ import annotations

from pydantic import BaseModel, Field


class SerpListing(BaseModel):
    rank: int = Field(ge=1, description="1-based organic position")
    title: str
    url: str
    snippet: str = ""
    domain: str = ""


class SerpSearchReport(BaseModel):
    keyword: str
    target_url: str
    listings: list[SerpListing] = Field(default_factory=list)
    target_serp_position: int | None = Field(
        default=None,
        description="Organic rank of target_url if found in listings",
    )


class CrawledPage(BaseModel):
    url: str
    title: str = ""
    headings: list[str] = Field(default_factory=list)
    paragraphs: list[str] = Field(default_factory=list)
    word_count: int = 0
    error: str | None = None


class PageCrawlReport(BaseModel):
    target: CrawledPage
    competitors: list[CrawledPage] = Field(default_factory=list)
    skipped: list[str] = Field(default_factory=list)
