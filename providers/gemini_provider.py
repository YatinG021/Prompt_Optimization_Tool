"""Google Gemini adapter with per-model retry/backoff and a fallback model chain."""

from __future__ import annotations

import time

from openai_prompt_optimizer.config.settings import AppSettings
from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider, ProviderError

TRANSIENT = ("503", "unavailable", "high demand", "429", "resource_exhausted", "rate limit")
SKIP_MODEL = TRANSIENT + ("404", "not found")


def _matches(exc: Exception, markers: tuple[str, ...]) -> bool:
    text = str(exc).lower()
    return any(m in text for m in markers)


class GeminiProvider(BaseLLMProvider):
    provider_name = "Gemini"

    def __init__(self, settings: AppSettings) -> None:
        if not settings.gemini_api_key:
            raise ProviderError("GEMINI_API_KEY or GOOGLE_API_KEY is not configured.")
        self.model_name = settings.gemini_model
        self._api_key = settings.gemini_api_key
        self._models = list(dict.fromkeys([settings.gemini_model, *settings.gemini_fallback_models]))
        self._max_retries = settings.provider_max_retries
        self._backoff = settings.provider_retry_backoff_seconds

    def _complete(self, *, system_prompt: str, user_prompt: str) -> str:
        from google import genai

        client = genai.Client(api_key=self._api_key)
        prompt = f"{system_prompt}\n\n{user_prompt}"
        last_error: Exception | None = None

        for model in self._models:
            try:
                text = self._generate_with_retries(client, model, prompt)
                if text:
                    self.model_name = model
                    return text
            except Exception as exc:
                last_error = exc
                if not _matches(exc, SKIP_MODEL):
                    break

        if last_error and _matches(last_error, TRANSIENT):
            raise ProviderError(
                f"Gemini is busy. Tried {', '.join(self._models)} "
                f"({self._max_retries} attempt(s) each). Please try again shortly."
            ) from last_error
        raise ProviderError(f"Gemini request failed: {last_error or 'empty response'}") from last_error

    def _generate_with_retries(self, client, model: str, prompt: str) -> str:  # noqa: ANN001
        for attempt in range(1, self._max_retries + 1):
            try:
                return client.models.generate_content(model=model, contents=prompt).text or ""
            except Exception as exc:
                if attempt == self._max_retries or not _matches(exc, TRANSIENT):
                    raise
                time.sleep(self._backoff * attempt)
        return ""
