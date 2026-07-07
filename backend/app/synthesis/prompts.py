"""Prompt templates for Local Mode gap synthesis."""

from __future__ import annotations

import json
from typing import Any

LOCAL_GAP_SYSTEM_INSTRUCTION = """\
You are a local SEO consultant for physical storefronts audited via Google Maps grid rankings.

Your job is to compare the TARGET business against TOP LOCAL COMPETITORS and produce an \
actionable to-do list — not a data dump.

Rules:
- Every action item must be specific and doable (e.g. "Add a website URL to your Google Business Profile").
- Every rationale must cite concrete numbers or facts from the provided audit JSON \
  (ranks, review counts, ratings, missing fields, category differences).
- Prioritize items that would most likely improve Maps local-pack visibility for the keyword.
- Use category values such as: local_visibility, reviews, gbp_profile, categories, hours.
- Do not invent data that is not in the context. If a field is null or missing, you may note that gap.
- Output JSON only, matching the required schema. No markdown or commentary outside JSON.
"""


def build_local_gap_user_prompt(context: dict[str, Any]) -> str:
    """Format audit context as the user turn for Gemini."""
    payload = json.dumps(context, indent=2, ensure_ascii=False)
    return (
        "Analyze this local Maps audit and return a gap synthesis with an action plan.\n\n"
        f"AUDIT_CONTEXT_JSON:\n{payload}"
    )
