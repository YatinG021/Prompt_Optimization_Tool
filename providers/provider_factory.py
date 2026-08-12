"""Factory for instantiating LLM provider adapters based on user selection or API key availability.

This module contains ProviderFactory, implementing logic for explicit provider creation
and auto-selecting the best available provider when requested.
"""

from __future__ import annotations

from openai_prompt_optimizer.config.settings import AppSettings, ProviderChoice, get_settings
from openai_prompt_optimizer.providers.anthropic_provider import AnthropicProvider
from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider, ProviderError
from openai_prompt_optimizer.providers.gemini_provider import GeminiProvider
from openai_prompt_optimizer.providers.openai_provider import OpenAIProvider


class ProviderFactory:
    """Factory class responsible for creating instances of concrete BaseLLMProvider.

    Attributes:
        settings: Application settings configuration instance.
    """

    def __init__(self, settings: AppSettings | None = None) -> None:
        """Initialize ProviderFactory with configuration settings.

        Args:
            settings: Optional AppSettings instance. Defaults to get_settings().
        """
        self.settings = settings or get_settings()

    def create(self, provider_choice: ProviderChoice) -> BaseLLMProvider:
        """Instantiate concrete provider adapter based on user choice or auto-selection.

        Args:
            provider_choice: User selection ('Auto Select Best Model', 'OpenAI', 'Anthropic', 'Gemini').

        Returns:
            BaseLLMProvider: Concrete provider instance (OpenAIProvider, AnthropicProvider, or GeminiProvider).
        """
        # Return explicit provider choice if matched
        if provider_choice == "OpenAI":
            return OpenAIProvider(self.settings)
        if provider_choice == "Anthropic":
            return AnthropicProvider(self.settings)
        if provider_choice == "Gemini":
            return GeminiProvider(self.settings)
        
        # Fall back to automatic provider selection based on configured API keys
        return self._auto_select()

    def _auto_select(self) -> BaseLLMProvider:
        """Automatically select and return the first configured provider in fallback order.

        Order of priority: OpenAI -> Anthropic -> Gemini.

        Returns:
            BaseLLMProvider: First matching configured provider instance.

        Raises:
            ProviderError: If no provider API keys are configured in environment.
        """
        if self.settings.openai_api_key:
            return OpenAIProvider(self.settings)
        if self.settings.anthropic_api_key:
            return AnthropicProvider(self.settings)
        if self.settings.gemini_api_key:
            return GeminiProvider(self.settings)
            
        raise ProviderError(
            "No API key found. Configure OPENAI_API_KEY, ANTHROPIC_API_KEY, GEMINI_API_KEY, or GOOGLE_API_KEY."
        )
