from __future__ import annotations

import time

from openai_prompt_optimizer.config.settings import AppSettings
from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider, ProviderError


class GeminiProvider(BaseLLMProvider):
    provider_name = "Gemini"

    def __init__(self, settings: AppSettings) -> None:
        if not settings.gemini_api_key:
            raise ProviderError("GEMINI_API_KEY or GOOGLE_API_KEY is not configured.")
        self.model_name = settings.gemini_model
        self._api_key = settings.gemini_api_key
        self._fallback_models = settings.gemini_fallback_models
        self._max_retries = settings.provider_max_retries
        self._backoff_seconds = settings.provider_retry_backoff_seconds

    def _complete(self, *, system_prompt: str, user_prompt: str) -> str:
        prompt = f"{system_prompt}\n\n{user_prompt}"
        model_candidates = self._model_candidates()
        last_error: Exception | None = None

        try:
            from google import genai

            client = genai.Client(api_key=self._api_key)
            for model_name in model_candidates:
                try:
                    text = self._generate_with_retries(client, model_name, prompt)
                    if text:
                        self.model_name = model_name
                        return text
                except Exception as exc:
                    last_error = exc
                    if not self._should_try_next_model(exc):
                        break
        except ModuleNotFoundError:
            pass

        try:
            import google.generativeai as genai_legacy

            genai_legacy.configure(api_key=self._api_key)
            for model_name in model_candidates:
                try:
                    model = genai_legacy.GenerativeModel(model_name)
                    response = model.generate_content(prompt)
                    text = getattr(response, "text", "") or ""
                    if text:
                        self.model_name = model_name
                        return text
                except Exception as exc:
                    last_error = exc
                    if not self._should_try_next_model(exc):
                        break
        except ModuleNotFoundError as exc:
            raise ProviderError("Gemini SDK is not installed. Run: pip install google-genai") from exc

        if last_error:
            raise ProviderError(self._friendly_error(last_error)) from last_error
        raise ProviderError("Gemini request failed: no response text was returned.")

    def _model_candidates(self) -> list[str]:
        candidates = [self.model_name, *self._fallback_models]
        seen: set[str] = set()
        return [model for model in candidates if not (model in seen or seen.add(model))]

    def _generate_with_retries(self, client, model_name: str, prompt: str) -> str:  # noqa: ANN001
        last_error: Exception | None = None
        for attempt in range(1, self._max_retries + 1):
            try:
                response = client.models.generate_content(model=model_name, contents=prompt)
                return getattr(response, "text", None) or ""
            except Exception as exc:
                last_error = exc
                if not self._is_retryable(exc) or attempt == self._max_retries:
                    raise
                time.sleep(self._backoff_seconds * attempt)

        if last_error:
            raise last_error
        return ""

    @staticmethod
    def _is_retryable(exc: Exception) -> bool:
        error_text = str(exc).lower()
        return any(
            marker in error_text
            for marker in ("503", "unavailable", "high demand", "429", "resource_exhausted", "rate limit")
        )

    @staticmethod
    def _should_try_next_model(exc: Exception) -> bool:
        error_text = str(exc).lower()
        return any(
            marker in error_text
            for marker in ("503", "unavailable", "high demand", "404", "not found", "429", "resource_exhausted")
        )

    def _friendly_error(self, exc: Exception) -> str:
        error_text = str(exc)
        if self._is_retryable(exc):
            return (
                "Gemini is temporarily unavailable or under high demand. "
                f"Tried {self._max_retries} retry attempt(s) per model and fallback models: "
                f"{', '.join(self._model_candidates())}. Please try again in a few minutes."
            )
        return f"Gemini request failed: {error_text}"
