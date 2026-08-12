"""Reasoning agent implementation.

This module provides ReasoningAgent, which generates concise non-technical explanations
describing prompt improvements, falling back to static explanation text if LLM calls fail.
"""

from __future__ import annotations

from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider, ProviderError
from openai_prompt_optimizer.utils.helpers import word_count


class ReasoningAgent:
    """Agent responsible for explaining prompt improvements in simple, non-technical language.

    Attributes:
        provider: Active BaseLLMProvider adapter instance.
    """

    # Static fallback explanation text used if LLM provider fails during reasoning generation
    FALLBACK_REASONING = (
        "The prompt was improved by making the goal clearer, adding structure, defining useful instructions, "
        "and specifying the expected output. This helps the AI understand the task better and produce a more "
        "focused, consistent, and useful response."
    )

    def __init__(self, provider: BaseLLMProvider) -> None:
        """Initialize ReasoningAgent with active LLM provider.

        Args:
            provider: Active BaseLLMProvider adapter instance.
        """
        self.provider = provider

    def run(self, *, original_prompt: str, optimized_prompt: str) -> str:
        """Generate explanation of prompt improvements.

        Args:
            original_prompt: Original user prompt text.
            optimized_prompt: Final optimized prompt text.

        Returns:
            str: Explanation string truncated to at most 50 words.
        """
        try:
            # Generate reasoning using active LLM provider
            reasoning = self.provider.generate_reasoning(
                original_prompt=original_prompt,
                optimized_prompt=optimized_prompt,
            )
        except ProviderError:
            # Fall back to default reasoning string if provider call fails
            reasoning = self.FALLBACK_REASONING

        # Truncate explanation to max 50 words if exceeded
        words = reasoning.split()
        if word_count(reasoning) > 50:
            reasoning = " ".join(words[:50]).rstrip(" .,") + "."
        return reasoning
