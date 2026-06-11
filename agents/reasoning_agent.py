from __future__ import annotations

from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider, ProviderError
from openai_prompt_optimizer.utils.helpers import word_count


class ReasoningAgent:
    FALLBACK_REASONING = (
        "The prompt was improved by making the goal clearer, adding structure, defining useful instructions, "
        "and specifying the expected output. This helps the AI understand the task better and produce a more "
        "focused, consistent, and useful response."
    )

    def __init__(self, provider: BaseLLMProvider) -> None:
        self.provider = provider

    def run(self, *, original_prompt: str, optimized_prompt: str) -> str:
        try:
            reasoning = self.provider.generate_reasoning(
                original_prompt=original_prompt,
                optimized_prompt=optimized_prompt,
            )
        except ProviderError:
            reasoning = self.FALLBACK_REASONING

        words = reasoning.split()
        if word_count(reasoning) > 50:
            reasoning = " ".join(words[:50]).rstrip(" .,") + "."
        return reasoning
