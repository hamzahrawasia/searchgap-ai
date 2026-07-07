"""Normalize and validate digital LLM gap synthesis into a strict final contract."""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from app.synthesis.models import DigitalGapSynthesisResult
from app.synthesis.serializer import (
    GapSerializationError,
    _PRIORITY_ORDER,
    _coerce_text,
    _normalize_action_item,
)

_DIGITAL_CATEGORY_MAP = {
    "content": "content_depth",
    "semantic": "semantic_entities",
    "entity": "semantic_entities",
    "heading": "headings",
    "technical": "technical_seo",
    "geo": "geo_visibility",
    "llm": "geo_visibility",
}


def _normalize_digital_category(value: Any) -> str:
    normalized = _coerce_text(value).lower().replace("-", " ")
    normalized = " ".join(normalized.split())
    if not normalized:
        return "content_depth"
    return _DIGITAL_CATEGORY_MAP.get(normalized, normalized.replace(" ", "_"))


def normalize_digital_gap_payload(
    raw: dict[str, Any],
    *,
    audit_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Coerce likely LLM drift into a structure close to model contract."""
    if not isinstance(raw, dict):
        raise GapSerializationError("Digital gap synthesis payload must be a JSON object")

    context = audit_context or {}
    keyword = _coerce_text(raw.get("keyword")) or _coerce_text(context.get("keyword"))
    target_url = _coerce_text(raw.get("target_url")) or _coerce_text(context.get("target_url"))
    target_name = _coerce_text(raw.get("target_name")) or _coerce_text(
        (context.get("target_page") or {}).get("title")
    )
    summary = _coerce_text(raw.get("summary"))

    serp_position = raw.get("serp_position")
    if serp_position is None:
        serp_position = context.get("target_serp_position")
    if serp_position is not None:
        try:
            serp_position = int(serp_position)
        except (TypeError, ValueError):
            serp_position = context.get("target_serp_position")

    gaps_raw = raw.get("gaps_identified", [])
    gaps_identified: list[str] = []
    if isinstance(gaps_raw, list):
        for item in gaps_raw:
            text = _coerce_text(item)
            if text and text not in gaps_identified:
                gaps_identified.append(text)

    action_raw = raw.get("action_plan", [])
    normalized_actions: list[dict[str, Any]] = []
    if isinstance(action_raw, list):
        for item in action_raw:
            normalized = _normalize_action_item(item)
            if normalized is not None:
                normalized["category"] = _normalize_digital_category(normalized["category"])
                normalized_actions.append(normalized)

    deduped: dict[str, dict[str, Any]] = {}
    for action in normalized_actions:
        key = action["title"].strip().lower()
        existing = deduped.get(key)
        if existing is None:
            deduped[key] = action
            continue
        if _PRIORITY_ORDER[action["priority"]] < _PRIORITY_ORDER[existing["priority"]]:
            deduped[key] = action

    action_plan = sorted(
        deduped.values(),
        key=lambda item: (_PRIORITY_ORDER[item["priority"]], item["title"].lower()),
    )

    return {
        "keyword": keyword,
        "target_url": target_url,
        "target_name": target_name,
        "summary": summary,
        "serp_position": serp_position,
        "gaps_identified": gaps_identified,
        "action_plan": action_plan,
    }


def serialize_digital_gap_payload(
    raw: dict[str, Any],
    *,
    audit_context: dict[str, Any] | None = None,
    max_action_items: int = 10,
    require_action_plan: bool = True,
) -> DigitalGapSynthesisResult:
    """Return a strict, normalized digital synthesis result safe for API/UI output."""
    if max_action_items < 1:
        raise ValueError("max_action_items must be >= 1")

    normalized = normalize_digital_gap_payload(raw, audit_context=audit_context)
    normalized["action_plan"] = normalized["action_plan"][:max_action_items]

    try:
        result = DigitalGapSynthesisResult.model_validate(normalized)
    except ValidationError as exc:
        raise GapSerializationError(f"Invalid digital synthesis payload: {exc}") from exc

    if require_action_plan and not result.action_plan:
        raise GapSerializationError("Digital synthesis action_plan must contain at least one item")

    return result
