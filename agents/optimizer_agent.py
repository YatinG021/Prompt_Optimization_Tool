from __future__ import annotations

from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider
from openai_prompt_optimizer.schemas import OptimizationDraft, PromptRunContext


class PromptOptimizationAgent:
    def __init__(self, provider: BaseLLMProvider) -> None:
        self.provider = provider

    def run(self, context: PromptRunContext) -> OptimizationDraft:
        optimized_prompt = self.provider.optimize_prompt(
            original_prompt=context.original_prompt,
            category=context.category,
            title=context.title,
            work=context.work,
            feedback=context.feedback,
        )
        return OptimizationDraft(optimized_prompt=optimized_prompt)
