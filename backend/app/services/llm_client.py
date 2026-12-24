"""Gemini REST client: text generation and embeddings.

Keeps the simple `llm_client.chat(system_prompt, user_prompt)` interface used by
the answer, viva and query decomposition services. The API key is sent in a
header, so it never appears in a URL or log line.
"""

import logging
import time

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

API_ROOT = "https://generativelanguage.googleapis.com/v1beta"
RETRY_STATUS = {429, 500, 502, 503, 504}


class LLMUnavailableError(Exception):
    """Gemini could not serve the request. The message is safe to show users."""


def gemini_post(model: str, method: str, payload: dict) -> dict:
    if not settings.gemini_api_key:
        raise LLMUnavailableError("The AI service is not configured (GEMINI_API_KEY is missing).")

    url = f"{API_ROOT}/models/{model}:{method}"
    attempts = settings.gemini_max_retries + 1
    for attempt in range(attempts):
        try:
            response = httpx.post(
                url,
                json=payload,
                headers={"x-goog-api-key": settings.gemini_api_key},
                timeout=settings.gemini_timeout_seconds,
            )
        except httpx.TimeoutException as exc:
            status, failure = None, exc
        except httpx.HTTPError as exc:
            status, failure = None, exc
        else:
            if response.status_code == 200:
                return response.json()
            status, failure = response.status_code, response.text[:500]

        logger.warning("Gemini %s failed (attempt %s, status %s): %s", method, attempt + 1, status, failure)
        if status is not None and status not in RETRY_STATUS:
            raise LLMUnavailableError(
                "The AI service rejected the request. Check the Gemini key and model name on the server."
            )
        if attempt < attempts - 1:
            time.sleep(2**attempt)

    if status == 429:
        raise LLMUnavailableError("The free AI quota is used up for now. Please try again later.")
    raise LLMUnavailableError("The AI service is busy or not responding. Please try again in a minute.")


class GeminiClient:
    def chat(self, system_prompt: str, user_prompt: str) -> str:
        data = gemini_post(
            settings.gemini_model,
            "generateContent",
            {
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                # Thinking tokens count against this limit, so keep it generous.
                "generationConfig": {"maxOutputTokens": 8192},
            },
        )
        try:
            parts = data["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
        except (KeyError, IndexError, TypeError):
            text = ""
        if not text:
            raise LLMUnavailableError("The AI service returned an empty answer. Please try again.")
        return text


llm_client = GeminiClient()
