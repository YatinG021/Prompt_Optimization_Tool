"""Creates the requested provider, or auto-selects the first one with an API key."""

from __future__ import annotations

from openai_prompt_optimizer.config.settings import AppSettings, ProviderChoice, get_settings
from openai_prompt_optimizer.providers.anthropic_provider import AnthropicProvider
from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider, ProviderError
from openai_prompt_optimizer.providers.gemini_provider import GeminiProvider
from openai_prompt_optimizer.providers.openai_provider import OpenAIProvider

PROVIDERS: dict[str, type[BaseLLMProvider]] = {
    "OpenAI": OpenAIProvider,
    "Anthropic": AnthropicProvider,
    "Gemini": GeminiProvider,
}


class ProviderFactory:
    def __init__(self, settings: AppSettings | None = None) -> None:
        self.settings = settings or get_settings()

    def available(self) -> list[str]:
        """Providers that have an API key configured, in auto-select priority order."""
        s = self.settings
        keys = {"OpenAI": s.openai_api_key, "Anthropic": s.anthropic_api_key, "Gemini": s.gemini_api_key}
        return [name for name, key in keys.items() if key]

    def create(self, provider_choice: ProviderChoice) -> BaseLLMProvider:
        if provider_choice in PROVIDERS:
            return PROVIDERS[provider_choice](self.settings)
        configured = self.available()
        if not configured:
            raise ProviderError(
                "No API key found. Configure OPENAI_API_KEY, ANTHROPIC_API_KEY, GEMINI_API_KEY, or GOOGLE_API_KEY."
            )
        return PROVIDERS[configured[0]](self.settings)
