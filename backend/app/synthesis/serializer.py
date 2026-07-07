"""Normalize and validate LLM gap synthesis into a strict final contract."""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from app.synthesis.models import LocalGapSynthesisResult

_PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}
_CATEGORY_MAP = {
    "local seo": "local_visibility",
    "local ranking": "local_visibility",
    "local pack": "local_visibility",
    "google business profile": "gbp_profile",
    "gbp": "gbp_profile",
    "profile": "gbp_profile",
    "reviews": "reviews",
    "review": "reviews",
    "categories": "categories",
    "category": "categories",
    "hours": "hours",
}


class GapSerializationError(ValueError):
    """Raised when synthesis output cannot be normalized into valid schema."""


def _coerce_text(value: Any, *, default: str = "") -> str:
    if value is None:
        return default
    text = str(value).strip()
    return text or default


def _normalize_priority(value: Any) -> str:
    normalized = _coerce_text(value).lower()
    if normalized in _PRIORITY_ORDER:
        return normalized
    if normalized in {"urgent", "critical"}:
        return "high"
    if normalized in {"normal", "moderate"}:
        return "medium"
    if normalized in {"minor", "nice to have"}:
        return "low"
    return "medium"


def _normalize_category(value: Any) -> str:
    normalized = _coerce_text(value).lower().replace("-", " ")
    normalized = " ".join(normalized.split())
    if not normalized:
        return "local_visibility"
    return _CATEGORY_MAP.get(normalized, normalized.replace(" ", "_"))


def _normalize_action_item(item: Any) -> dict[str, Any] | None:
    if not isinstance(item, dict):
        return None

    title = _coerce_text(item.get("title"))
    description = _coerce_text(item.get("description"))
    rationale = _coerce_text(item.get("rationale"))
    if not title or not description or not rationale:
        return None

    return {
        "priority": _normalize_priority(item.get("priority")),
        "category": _normalize_category(item.get("category")),
        "title": title[:160],
        "description": description,
        "rationale": rationale,
    }


def normalize_local_gap_payload(
    raw: dict[str, Any],
    *,
    audit_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Coerce likely LLM drift into a structure close to model contract."""
    if not isinstance(raw, dict):
        raise GapSerializationError("Gap synthesis payload must be a JSON object")

    context = audit_context or {}
    target_from_context = context.get("target", {})
    target_profile = (
        target_from_context.get("profile", {})
        if isinstance(target_from_context, dict)
        else {}
    )

    keyword = _coerce_text(raw.get("keyword")) or _coerce_text(context.get("keyword"))
    target_name = _coerce_text(raw.get("target_name")) or _coerce_text(
        target_profile.get("name")
    )
    summary = _coerce_text(raw.get("summary"))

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
        "target_name": target_name,
        "summary": summary,
        "gaps_identified": gaps_identified,
        "action_plan": action_plan,
    }


def serialize_local_gap_payload(
    raw: dict[str, Any],
    *,
    audit_context: dict[str, Any] | None = None,
    max_action_items: int = 10,
    require_action_plan: bool = True,
) -> LocalGapSynthesisResult:
    """Return a strict, normalized synthesis result safe for API/UI output."""
    if max_action_items < 1:
        raise ValueError("max_action_items must be >= 1")

    normalized = normalize_local_gap_payload(raw, audit_context=audit_context)
    normalized["action_plan"] = normalized["action_plan"][:max_action_items]

    try:
        result = LocalGapSynthesisResult.model_validate(normalized)
    except ValidationError as exc:
        raise GapSerializationError(f"Invalid synthesis payload: {exc}") from exc

    if require_action_plan and not result.action_plan:
        raise GapSerializationError("Synthesis action_plan must contain at least one item")

    return result
