from __future__ import annotations

from openai_prompt_optimizer.config.settings import AppSettings
from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider, ProviderError


class AnthropicProvider(BaseLLMProvider):
    provider_name = "Anthropic"

    def __init__(self, settings: AppSettings) -> None:
        if not settings.anthropic_api_key:
            raise ProviderError("ANTHROPIC_API_KEY is not configured.")
        self.model_name = settings.anthropic_model
        self._api_key = settings.anthropic_api_key

    def _complete(self, *, system_prompt: str, user_prompt: str) -> str:
        try:
            from anthropic import Anthropic
        except ModuleNotFoundError as exc:
            raise ProviderError("Anthropic SDK is not installed. Run: pip install anthropic") from exc

        client = Anthropic(api_key=self._api_key)
        try:
            response = client.messages.create(
                model=self.model_name,
                max_tokens=1800,
                temperature=0.2,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            return "".join(block.text for block in response.content if getattr(block, "type", "") == "text")
        except Exception as exc:
            raise ProviderError(f"Anthropic request failed: {exc}") from exc
