"""Anthropic LLM provider adapter implementation.

This module provides AnthropicProvider, inheriting from BaseLLMProvider, to handle
completion requests sent to Anthropic Claude API endpoints via the official anthropic SDK.
"""

from __future__ import annotations

from openai_prompt_optimizer.config.settings import AppSettings
from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider, ProviderError


class AnthropicProvider(BaseLLMProvider):
    """Concrete provider implementation for Anthropic Claude models.

    Attributes:
        provider_name: Human-readable name set to 'Anthropic'.
        model_name: Configured Anthropic model name (e.g., 'claude-3-5-sonnet-latest').
    """

    provider_name = "Anthropic"

    def __init__(self, settings: AppSettings) -> None:
        """Initialize AnthropicProvider with configuration settings.

        Args:
            settings: AppSettings instance containing API keys and model choices.

        Raises:
            ProviderError: If ANTHROPIC_API_KEY is not configured in settings.
        """
        if not settings.anthropic_api_key:
            raise ProviderError("ANTHROPIC_API_KEY is not configured.")
        self.model_name = settings.anthropic_model
        self._api_key = settings.anthropic_api_key

    def _complete(self, *, system_prompt: str, user_prompt: str) -> str:
        """Execute messages API request to Anthropic Claude.

        Args:
            system_prompt: System instruction message.
            user_prompt: User input prompt message.

        Returns:
            str: Generated completion text from Anthropic API response.

        Raises:
            ProviderError: If anthropic SDK is missing or API request fails.
        """
        # Ensure Anthropic SDK dependency is installed
        try:
            from anthropic import Anthropic
        except ModuleNotFoundError as exc:
            raise ProviderError("Anthropic SDK is not installed. Run: pip install anthropic") from exc

        client = Anthropic(api_key=self._api_key)
        
        # Dispatch message request to Anthropic Claude API
        try:
            response = client.messages.create(
                model=self.model_name,
                max_tokens=1800,
                temperature=0.2,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )
            # Concatenate text blocks from response
            return "".join(block.text for block in response.content if getattr(block, "type", "") == "text")
        except Exception as exc:
            raise ProviderError(f"Anthropic request failed: {exc}") from exc
