"""OpenAI LLM provider adapter implementation.

This module provides OpenAIProvider, inheriting from BaseLLMProvider, to handle
completion requests sent to OpenAI API endpoints via the official openai SDK.
"""

from __future__ import annotations

from openai_prompt_optimizer.config.settings import AppSettings
from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider, ProviderError


class OpenAIProvider(BaseLLMProvider):
    """Concrete provider implementation for OpenAI models.

    Attributes:
        provider_name: Human-readable name set to 'OpenAI'.
        model_name: Configured OpenAI model name (e.g., 'gpt-4o').
    """

    provider_name = "OpenAI"

    def __init__(self, settings: AppSettings) -> None:
        """Initialize OpenAIProvider with configuration settings.

        Args:
            settings: AppSettings instance containing API keys and model choices.

        Raises:
            ProviderError: If OPENAI_API_KEY is not configured in settings.
        """
        if not settings.openai_api_key:
            raise ProviderError("OPENAI_API_KEY is not configured.")
        self.model_name = settings.openai_model
        self._api_key = settings.openai_api_key

    def _complete(self, *, system_prompt: str, user_prompt: str) -> str:
        """Execute chat completion API request to OpenAI.

        Args:
            system_prompt: System instruction message.
            user_prompt: User input prompt message.

        Returns:
            str: Generated completion text from OpenAI API response.

        Raises:
            ProviderError: If openai SDK is missing or API request fails.
        """
        # Ensure OpenAI SDK dependency is installed
        try:
            from openai import OpenAI
        except ModuleNotFoundError as exc:
            raise ProviderError("OpenAI SDK is not installed. Run: pip install openai") from exc

        client = OpenAI(api_key=self._api_key)
        
        # Attempt primary responses endpoint if available in SDK environment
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
            # Fall back to chat completions API if responses API call is unsupported
            pass

        # Standard OpenAI Chat Completions API invocation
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
