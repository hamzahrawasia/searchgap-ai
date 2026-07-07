"""Google Gemini provider for Local Mode gap synthesis."""

from __future__ import annotations

import json
from typing import Any

from google import genai
from google.genai import types

from app.synthesis.models import DigitalGapSynthesisResult, LocalGapSynthesisResult
from app.synthesis.prompts import LOCAL_GAP_SYSTEM_INSTRUCTION, build_local_gap_user_prompt
from app.synthesis.digital_prompts import (
    DIGITAL_GAP_SYSTEM_INSTRUCTION,
    build_digital_gap_user_prompt,
)

DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"


class GeminiGapSynthesisProvider:
    """GapSynthesisProvider backed by Gemini structured JSON output."""

    def __init__(
        self,
        api_key: str,
        *,
        model: str = DEFAULT_GEMINI_MODEL,
        temperature: float = 0.2,
    ) -> None:
        if not api_key.strip():
            raise ValueError("Gemini API key must not be empty")
        self._client = genai.Client(api_key=api_key.strip())
        self._model = model.strip()
        self._temperature = temperature

    async def synthesize_local_gap(self, context: dict[str, Any]) -> dict[str, Any]:
        user_prompt = build_local_gap_user_prompt(context)
        config = types.GenerateContentConfig(
            system_instruction=LOCAL_GAP_SYSTEM_INSTRUCTION,
            response_mime_type="application/json",
            response_schema=LocalGapSynthesisResult,
            temperature=self._temperature,
        )

        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=user_prompt,
                config=config,
            )
        except Exception as exc:
            from google.genai.errors import ClientError

            from app.exceptions import gemini_error_to_external

            if isinstance(exc, ClientError):
                raise gemini_error_to_external(exc) from exc
            raise

        text = response.text
        if not text or not text.strip():
            raise ValueError("Gemini returned empty response text")

        payload = json.loads(text)
        if not isinstance(payload, dict):
            raise ValueError("Gemini response must be a JSON object")
        return payload

    async def synthesize_digital_gap(self, context: dict[str, Any]) -> dict[str, Any]:
        user_prompt = build_digital_gap_user_prompt(context)
        config = types.GenerateContentConfig(
            system_instruction=DIGITAL_GAP_SYSTEM_INSTRUCTION,
            response_mime_type="application/json",
            response_schema=DigitalGapSynthesisResult,
            temperature=self._temperature,
        )

        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=user_prompt,
                config=config,
            )
        except Exception as exc:
            from google.genai.errors import ClientError

            from app.exceptions import gemini_error_to_external

            if isinstance(exc, ClientError):
                raise gemini_error_to_external(exc) from exc
            raise

        text = response.text
        if not text or not text.strip():
            raise ValueError("Gemini returned empty response text")

        payload = json.loads(text)
        if not isinstance(payload, dict):
            raise ValueError("Gemini response must be a JSON object")
        return payload
