"""Contract for LLM gap synthesis providers — Gemini, mock, or future vendors."""

from __future__ import annotations

from typing import Any, Protocol


class GapSynthesisProvider(Protocol):
    """Turn structured audit context into a gap synthesis JSON object."""

    async def synthesize_local_gap(self, context: dict[str, Any]) -> dict[str, Any]:
        """
        Return a JSON object matching ``LocalGapSynthesisResult``.

        Implementations must not return conversational text — only structured data.
        """
        ...

    async def synthesize_digital_gap(self, context: dict[str, Any]) -> dict[str, Any]:
        """
        Return a JSON object matching ``DigitalGapSynthesisResult``.

        Implementations must not return conversational text — only structured data.
        """
        ...
