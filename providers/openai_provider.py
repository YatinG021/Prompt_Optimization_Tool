"""OpenAI adapter (Chat Completions API)."""

from __future__ import annotations

from openai_prompt_optimizer.config.settings import AppSettings
from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider, ProviderError


class OpenAIProvider(BaseLLMProvider):
    provider_name = "OpenAI"

    def __init__(self, settings: AppSettings) -> None:
        if not settings.openai_api_key:
            raise ProviderError("OPENAI_API_KEY is not configured.")
        self.model_name = settings.openai_model
        self._api_key = settings.openai_api_key

    def _complete(self, *, system_prompt: str, user_prompt: str) -> str:
        from openai import OpenAI

        try:
            response = OpenAI(api_key=self._api_key).chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                response_format={"type": "json_object"},
            )
            return response.choices[0].message.content or ""
        except Exception as exc:
            raise ProviderError(f"OpenAI request failed: {exc}") from exc
