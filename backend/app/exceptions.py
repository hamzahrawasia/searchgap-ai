"""User-facing errors for external API failures (Serper, Google Places, Gemini)."""

from __future__ import annotations

import httpx


class ExternalServiceError(Exception):
    """Raised when a third-party API call fails in a way the user can act on."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int = 502,
        service: str = "external",
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.service = service


def _extract_api_message(response: httpx.Response) -> str:
    try:
        payload = response.json()
        if isinstance(payload, dict):
            error = payload.get("error")
            if isinstance(error, dict) and error.get("message"):
                return str(error["message"])
            if payload.get("message"):
                return str(payload["message"])
            if payload.get("detail"):
                return str(payload["detail"])
    except Exception:
        pass
    text = response.text.strip()
    return text[:300] if text else response.reason_phrase


def httpx_error_to_external(
    exc: httpx.HTTPStatusError,
    *,
    service: str,
) -> ExternalServiceError:
    """Map httpx HTTP errors from Serper or similar APIs to friendly messages."""
    status = exc.response.status_code
    detail = _extract_api_message(exc.response)

    if status == 401:
        return ExternalServiceError(
            f"{service} rejected the API key (401). Check your key in .env and restart the API.",
            status_code=502,
            service=service,
        )
    if status == 403:
        return ExternalServiceError(
            f"{service} denied permission (403): {detail}",
            status_code=502,
            service=service,
        )
    if status == 429:
        return ExternalServiceError(
            f"{service} rate limit or quota exceeded (429). Wait a moment or check your plan/billing.",
            status_code=429,
            service=service,
        )
    if status >= 500:
        return ExternalServiceError(
            f"{service} is temporarily unavailable ({status}): {detail}",
            status_code=502,
            service=service,
        )
    return ExternalServiceError(
        f"{service} request failed ({status}): {detail}",
        status_code=502,
        service=service,
    )


def gemini_error_to_external(exc: Exception) -> ExternalServiceError:
    """Map google-genai ClientError / API failures to friendly messages."""
    from google.genai.errors import APIError

    service = "gemini"
    status_code = 502
    message = str(exc)

    if isinstance(exc, APIError):
        status_code = int(exc.code) if exc.code else 502
        if exc.message:
            message = str(exc.message)

    lowered = message.lower()
    if status_code == 429 or "resource_exhausted" in lowered or "quota" in lowered:
        return ExternalServiceError(
            "Gemini API quota exhausted. Add credits at https://ai.studio/projects "
            "or set GAP_SYNTHESIS_PROVIDER=mock in .env for development.",
            status_code=429,
            service=service,
        )
    if status_code == 401 or "api key not valid" in lowered or "invalid api key" in lowered:
        return ExternalServiceError(
            "Gemini API key is invalid. Check GEMINI_API_KEY in .env and restart the API.",
            status_code=502,
            service=service,
        )
    if status_code == 403 or "permission" in lowered:
        return ExternalServiceError(
            f"Gemini API permission denied: {message}",
            status_code=502,
            service=service,
        )
    return ExternalServiceError(
        f"Gemini API error: {message}",
        status_code=502 if status_code >= 500 else status_code,
        service=service,
    )
