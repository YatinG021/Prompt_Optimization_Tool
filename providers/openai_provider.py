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
        try:
            from openai import OpenAI
        except ModuleNotFoundError as exc:
            raise ProviderError("OpenAI SDK is not installed. Run: pip install openai") from exc

        client = OpenAI(api_key=self._api_key)
        try:
            response = client.responses.create(
                model=self.model_name,
                input=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            output_text = getattr(response, "output_text", None)
            if output_text:
                return output_text
        except Exception:
            # Some older SDK/model combinations may not support Responses API.
            pass

        try:
            response = client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.2,
            )
            return response.choices[0].message.content or ""
        except Exception as exc:
            raise ProviderError(f"OpenAI request failed: {exc}") from exc
