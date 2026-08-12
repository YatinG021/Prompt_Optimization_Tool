"""Abstract base class and contract definition for LLM provider adapters.

This module defines BaseLLMProvider, providing shared methods for template formatting,
JSON payload extraction, text normalization, and raising standardized ProviderError exceptions.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from openai_prompt_optimizer.config.prompts import (
    BASE_OPTIMIZATION_PROMPT,
    OPTIMIZER_SYSTEM_PROMPT,
    REASONING_SYSTEM_PROMPT,
    REASONING_USER_PROMPT,
)
from openai_prompt_optimizer.utils.helpers import extract_json_object, normalize_text


class ProviderError(RuntimeError):
    """Exception raised when an LLM provider encounters an unrecoverable runtime error."""


class BaseLLMProvider(ABC):
    """Abstract base class for all concrete LLM provider implementation adapters.

    Attributes:
        provider_name: Human-readable name of provider (e.g., 'OpenAI', 'Anthropic', 'Gemini').
        model_name: Specific model identifier used for requests (e.g., 'gpt-4o').
    """

    provider_name: str
    model_name: str

    def optimize_prompt(
        self,
        *,
        original_prompt: str,
        category: str,
        title: str,
        work: str,
        feedback: str | None = None,
    ) -> str:
        """Format templates and call concrete LLM provider to optimize a prompt.

        Args:
            original_prompt: Raw prompt text submitted by user.
            category: Detected prompt domain category.
            title: Inferred short title header for prompt context.
            work: Detailed user task/work description.
            feedback: Optional validation feedback from previous retry iteration.

        Returns:
            str: Normalized optimized prompt string.

        Raises:
            ProviderError: If LLM returns missing or invalid JSON structure.
        """
        # Format universal prompt template with category, title, work content, and feedback
        user_prompt = BASE_OPTIMIZATION_PROMPT.format(
            CATEGORY=category,
            TITLE=title,
            WORK=work,
            FEEDBACK=feedback or "None",
        )
        
        # Dispatch completion call to concrete sub-class provider implementation
        response = self._complete(system_prompt=OPTIMIZER_SYSTEM_PROMPT, user_prompt=user_prompt)
        
        # Parse JSON output from raw text response
        data = extract_json_object(response)
        optimized_prompt = data.get("optimized_prompt")
        
        # Validate that optimized_prompt field exists and is non-empty
        if not isinstance(optimized_prompt, str) or not optimized_prompt.strip():
            raise ProviderError("Provider returned an invalid optimized_prompt.")
            
        return normalize_text(optimized_prompt)

    def generate_reasoning(self, *, original_prompt: str, optimized_prompt: str) -> str:
        """Call LLM provider to generate a short non-technical explanation of prompt improvements.

        Args:
            original_prompt: Original user prompt text.
            optimized_prompt: Newly generated optimized prompt text.

        Returns:
            str: Normalized reasoning string.

        Raises:
            ProviderError: If LLM returns missing or invalid reasoning JSON.
        """
        # Format reasoning template with original and optimized prompts
        user_prompt = REASONING_USER_PROMPT.format(
            ORIGINAL_PROMPT=original_prompt,
            OPTIMIZED_PROMPT=optimized_prompt,
        )
        
        # Dispatch completion call to concrete sub-class provider implementation
        response = self._complete(system_prompt=REASONING_SYSTEM_PROMPT, user_prompt=user_prompt)
        
        # Extract JSON object from raw response
        data = extract_json_object(response)
        reasoning = data.get("reasoning")
        
        # Validate reasoning string existence and content
        if not isinstance(reasoning, str) or not reasoning.strip():
            raise ProviderError("Provider returned an invalid reasoning response.")
            
        return normalize_text(reasoning)

    @abstractmethod
    def _complete(self, *, system_prompt: str, user_prompt: str) -> str:
        """Abstract completion method implemented by concrete provider adapters.

        Args:
            system_prompt: System prompt instruction for LLM.
            user_prompt: User prompt content for LLM.

        Returns:
            str: Raw text completion response returned by LLM API.
        """
