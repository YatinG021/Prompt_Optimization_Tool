"""Generates an optimized prompt draft through the selected provider."""

from __future__ import annotations

from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider
from openai_prompt_optimizer.schemas import OptimizationDraft, PromptRunContext


class PromptOptimizationAgent:
    def __init__(self, provider: BaseLLMProvider) -> None:
        self.provider = provider

    def run(self, context: PromptRunContext) -> OptimizationDraft:
        return OptimizationDraft(optimized_prompt=self.provider.optimize_prompt(**context.model_dump()))
