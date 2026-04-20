from __future__ import annotations

import logging
from typing import Any

from google import genai

from backend.core.config import settings
from backend.services.api_rotation import APIKeyRotation

logger = logging.getLogger(__name__)

_rotation = APIKeyRotation(settings.gemini_keys_list)


class GeminiClient:
    """Gemini-backed assistant with server-side API-key rotation."""

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.model = model or settings.gemini_model
        self._single_key = api_key.strip() if isinstance(api_key, str) and api_key.strip() else None

    def enabled(self) -> bool:
        return bool(self._single_key or _rotation.has_keys())

    def _pick_highlights(self, context: str, max_items: int = 3) -> list[str]:
        lines = [line.strip("- ") for line in context.splitlines() if line.strip().startswith("-")]
        picks: list[str] = []
        for line in lines[:max_items]:
            name = line.split("|", 1)[0].strip()
            if name:
                picks.append(name)
        return picks

    def _fallback_response(self, prompt: str, context: str) -> str:
        highlights = self._pick_highlights(context)
        lowered = prompt.lower()
        styles: list[str] = []
        for key, label in [
            ("cheap", "budget-friendly"),
            ("affordable", "budget-friendly"),
            ("pho", "pho-focused"),
            ("cafe", "cafe-friendly"),
            ("coffee", "coffee-friendly"),
            ("family", "family-friendly"),
            ("romantic", "date-friendly"),
            ("vegan", "vegan-friendly"),
        ]:
            if key in lowered:
                styles.append(label)

        if highlights:
            lead = ", ".join(highlights[:2])
            intro = f"I found {lead} among the strongest matches."
        else:
            intro = "I could not find a strong match in the database, so I am giving a general suggestion."

        style_text = ""
        if styles:
            style_text = f" The request looks {', '.join(dict.fromkeys(styles))}."

        recommendation_lines = []
        for idx, name in enumerate(highlights, start=1):
            recommendation_lines.append(f"{idx}. {name}")

        if recommendation_lines:
            recommendations = "\n".join(recommendation_lines)
        else:
            recommendations = "Try widening the search radius or adding a cuisine preference."

        return (
            f"{intro}{style_text}\n\n"
            f"Recommended picks:\n{recommendations}\n\n"
            f"Tip: refine by cuisine, price, or distance for better results."
        )

    def _build_prompt(self, prompt: str, context: str) -> str:
        context = (context or "").strip()
        if len(context) > 6000:
            context = context[:6000] + "\n..."

        return (
            "You are a helpful restaurant recommendation assistant for Hanoi. "
            "Use the provided context only. Be concise, practical, and avoid inventing facts.\n\n"
            f"User request:\n{prompt.strip()}\n\n"
            f"Retrieved context:\n{context or 'No context available.'}\n\n"
            "Write a short answer that names the best matches and gives one-line reasoning."
        )

    def _extract_text(self, response: Any) -> str:
        text = getattr(response, "text", None)
        if isinstance(text, str) and text.strip():
            return text.strip()

        candidates = getattr(response, "candidates", None)
        if candidates:
            chunks: list[str] = []
            for candidate in candidates:
                content = getattr(candidate, "content", None)
                parts = getattr(content, "parts", None) if content is not None else None
                if not parts:
                    continue
                for part in parts:
                    part_text = getattr(part, "text", None)
                    if isinstance(part_text, str) and part_text.strip():
                        chunks.append(part_text.strip())
            if chunks:
                return "\n".join(chunks).strip()

        return ""

    def _looks_retryable(self, exc: Exception) -> bool:
        message = str(exc).lower()
        retryable_signals = [
            "429",
            "rate limit",
            "resource_exhausted",
            "too many requests",
            "deadline exceeded",
            "timeout",
            "temporarily unavailable",
            "internal server error",
            "503",
        ]
        return any(signal in message for signal in retryable_signals)

    def generate(self, prompt: str, context: str = "", temperature: float = 0.2) -> str:
        prompt_text = self._build_prompt(prompt, context)
        keys = [self._single_key] if self._single_key else _rotation.keys

        if not keys:
            logger.warning("No GEMINI_API_KEYS configured; using fallback assistant response.")
            return self._fallback_response(prompt, context)

        last_error: Exception | None = None
        attempts = max(1, len(keys))

        for _ in range(attempts):
            api_key = self._single_key or _rotation.next_key()
            if not api_key:
                break

            try:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model=self.model,
                    contents=prompt_text,
                )
                text = self._extract_text(response)
                if text:
                    return text
                last_error = RuntimeError("Gemini response was empty")
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if not self._looks_retryable(exc):
                    logger.exception("Gemini request failed with a non-retryable error")
                else:
                    logger.warning("Gemini request failed; rotating to the next API key")

        if last_error is not None:
            logger.warning("Gemini fallback used after API failures: %s", last_error)
        return self._fallback_response(prompt, context)
