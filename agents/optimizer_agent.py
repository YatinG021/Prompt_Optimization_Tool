"""Prompt optimization agent implementation.

This module provides PromptOptimizationAgent, which receives prompt context and delegates
the generation of enhanced prompts to a provider-independent BaseLLMProvider adapter.
"""

from __future__ import annotations

from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider
from openai_prompt_optimizer.schemas import OptimizationDraft, PromptRunContext


class PromptOptimizationAgent:
    """Agent responsible for generating optimized prompt drafts using LLM providers.

    Attributes:
        provider: Active BaseLLMProvider adapter instance.
    """

    def __init__(self, provider: BaseLLMProvider) -> None:
        """Initialize PromptOptimizationAgent with active LLM provider.

        Args:
            provider: Concrete BaseLLMProvider adapter instance.
        """
        self.provider = provider

    def run(self, context: PromptRunContext) -> OptimizationDraft:
        """Execute prompt optimization request via LLM provider adapter.

        Args:
            context: PromptRunContext containing original prompt, category, title, work, and feedback.

        Returns:
            OptimizationDraft: Model containing generated optimized prompt text.
        """
        # Call provider optimize_prompt method passing contextual parameters
        optimized_prompt = self.provider.optimize_prompt(
            original_prompt=context.original_prompt,
            category=context.category,
            title=context.title,
            work=context.work,
            feedback=context.feedback,
        )
        return OptimizationDraft(optimized_prompt=optimized_prompt)
