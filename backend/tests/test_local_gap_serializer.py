from __future__ import annotations

import pytest

from app.synthesis.serializer import (
    GapSerializationError,
    normalize_local_gap_payload,
    serialize_local_gap_payload,
)


def _raw_payload() -> dict[str, object]:
    return {
        "keyword": "plumber",
        "target_name": "Joe's Emergency Plumbing",
        "summary": "Summary text",
        "gaps_identified": ["Gap one", "", "Gap one"],
        "action_plan": [
            {
                "priority": "High",
                "category": "Google Business Profile",
                "title": "Add website",
                "description": "Add a website URL to GBP.",
                "rationale": "Competitors have websites.",
            },
            {
                "priority": "medium",
                "category": "gbp",
                "title": "add website",
                "description": "Duplicate lowercase title.",
                "rationale": "Duplicate should be removed.",
            },
            {
                "priority": "minor",
                "category": "review",
                "title": "Collect reviews",
                "description": "Ask customers after each job.",
                "rationale": "Competitor has more reviews.",
            },
        ],
    }


def test_normalize_local_gap_payload_dedupes_and_maps_fields() -> None:
    normalized = normalize_local_gap_payload(_raw_payload())

    assert normalized["gaps_identified"] == ["Gap one"]
    assert len(normalized["action_plan"]) == 2
    assert normalized["action_plan"][0]["priority"] == "high"
    assert normalized["action_plan"][0]["category"] == "gbp_profile"
    assert normalized["action_plan"][1]["priority"] == "low"
    assert normalized["action_plan"][1]["category"] == "reviews"


def test_serialize_local_gap_payload_uses_context_fallbacks() -> None:
    raw = {
        "summary": "Summary text",
        "gaps_identified": [],
        "action_plan": [
            {
                "priority": "medium",
                "category": "local seo",
                "title": "Improve local rank",
                "description": "Add more local citations.",
                "rationale": "Competitor outranks target in grid.",
            }
        ],
    }
    context = {
        "keyword": "plumber",
        "target": {"profile": {"name": "Joe's Emergency Plumbing"}},
    }

    result = serialize_local_gap_payload(raw, audit_context=context)
    assert result.keyword == "plumber"
    assert result.target_name == "Joe's Emergency Plumbing"
    assert result.action_plan[0].category == "local_visibility"


def test_serialize_local_gap_payload_enforces_non_empty_action_plan() -> None:
    raw = {
        "keyword": "plumber",
        "target_name": "Joe's Emergency Plumbing",
        "summary": "Summary text",
        "gaps_identified": [],
        "action_plan": [],
    }
    with pytest.raises(GapSerializationError, match="action_plan"):
        serialize_local_gap_payload(raw)
