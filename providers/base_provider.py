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
    """Raised when an LLM provider cannot complete a request."""


class BaseLLMProvider(ABC):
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
        user_prompt = BASE_OPTIMIZATION_PROMPT.format(
            CATEGORY=category,
            TITLE=title,
            WORK=work,
            FEEDBACK=feedback or "None",
        )
        response = self._complete(system_prompt=OPTIMIZER_SYSTEM_PROMPT, user_prompt=user_prompt)
        data = extract_json_object(response)
        optimized_prompt = data.get("optimized_prompt")
        if not isinstance(optimized_prompt, str) or not optimized_prompt.strip():
            raise ProviderError("Provider returned an invalid optimized_prompt.")
        return normalize_text(optimized_prompt)

    def generate_reasoning(self, *, original_prompt: str, optimized_prompt: str) -> str:
        user_prompt = REASONING_USER_PROMPT.format(
            ORIGINAL_PROMPT=original_prompt,
            OPTIMIZED_PROMPT=optimized_prompt,
        )
        response = self._complete(system_prompt=REASONING_SYSTEM_PROMPT, user_prompt=user_prompt)
        data = extract_json_object(response)
        reasoning = data.get("reasoning")
        if not isinstance(reasoning, str) or not reasoning.strip():
            raise ProviderError("Provider returned an invalid reasoning response.")
        return normalize_text(reasoning)

    @abstractmethod
    def _complete(self, *, system_prompt: str, user_prompt: str) -> str:
        """Send a completion request to the concrete provider."""
