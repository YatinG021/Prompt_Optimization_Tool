from __future__ import annotations

from openai_prompt_optimizer.config.settings import AppSettings, ProviderChoice, get_settings
from openai_prompt_optimizer.providers.anthropic_provider import AnthropicProvider
from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider, ProviderError
from openai_prompt_optimizer.providers.gemini_provider import GeminiProvider
from openai_prompt_optimizer.providers.openai_provider import OpenAIProvider


class ProviderFactory:
    def __init__(self, settings: AppSettings | None = None) -> None:
        self.settings = settings or get_settings()

    def create(self, provider_choice: ProviderChoice) -> BaseLLMProvider:
        if provider_choice == "OpenAI":
            return OpenAIProvider(self.settings)
        if provider_choice == "Anthropic":
            return AnthropicProvider(self.settings)
        if provider_choice == "Gemini":
            return GeminiProvider(self.settings)
        return self._auto_select()

    def _auto_select(self) -> BaseLLMProvider:
        if self.settings.openai_api_key:
            return OpenAIProvider(self.settings)
        if self.settings.anthropic_api_key:
            return AnthropicProvider(self.settings)
        if self.settings.gemini_api_key:
            return GeminiProvider(self.settings)
        raise ProviderError(
            "No API key found. Configure OPENAI_API_KEY, ANTHROPIC_API_KEY, GEMINI_API_KEY, or GOOGLE_API_KEY."
        )
