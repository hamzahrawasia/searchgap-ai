"""LLM gap synthesis for Local and (future) Digital audit modes."""

from app.synthesis.context import build_local_gap_context
from app.synthesis.local_gap import synthesize_local_gap, synthesize_local_gap_for_target
from app.synthesis.models import ActionItem, LocalGapSynthesisResult
from app.synthesis.serializer import (
    GapSerializationError,
    normalize_local_gap_payload,
    serialize_local_gap_payload,
)

__all__ = [
    "ActionItem",
    "GapSerializationError",
    "LocalGapSynthesisResult",
    "build_local_gap_context",
    "normalize_local_gap_payload",
    "serialize_local_gap_payload",
    "synthesize_local_gap",
    "synthesize_local_gap_for_target",
]
