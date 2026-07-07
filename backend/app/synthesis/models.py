"""Pydantic models for Local Mode gap synthesis output."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class ActionItem(BaseModel):
    """One actionable recommendation for the business owner."""

    priority: Literal["high", "medium", "low"]
    category: str = Field(
        description="Theme bucket, e.g. local_visibility, reviews, gbp_profile",
    )
    title: str = Field(min_length=1, max_length=160)
    description: str = Field(min_length=1, description="What to do")
    rationale: str = Field(
        min_length=1,
        description="Why — must cite specific data from the audit context",
    )


class LocalGapSynthesisResult(BaseModel):
    """Structured gap analysis and to-do list for a local business audit."""

    keyword: str
    target_name: str
    summary: str = Field(
        description="Two or three sentence executive summary of the visibility gap",
    )
    gaps_identified: list[str] = Field(
        default_factory=list,
        description="Short bullet themes describing gaps vs competitors",
    )
    action_plan: list[ActionItem] = Field(default_factory=list)


class DigitalGapSynthesisResult(BaseModel):
    """Structured gap analysis and to-do list for a digital/online audit."""

    keyword: str
    target_url: str
    target_name: str
    summary: str = Field(
        description="Two or three sentence executive summary of the content/semantic gap",
    )
    serp_position: int | None = Field(
        default=None,
        description="Organic SERP position of target URL, if ranked in top results",
    )
    gaps_identified: list[str] = Field(
        default_factory=list,
        description="Missing semantic entities, topics, or structural patterns vs competitors",
    )
    action_plan: list[ActionItem] = Field(default_factory=list)
