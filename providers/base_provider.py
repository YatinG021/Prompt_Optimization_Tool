"""Provider contract: shared prompt formatting + JSON parsing; subclasses only implement `_complete`."""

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
    """Raised when an LLM provider cannot produce a usable result."""


class BaseLLMProvider(ABC):
    provider_name: str
    model_name: str

    def optimize_prompt(self, *, original_prompt: str, category: str, title: str, work: str,
                        feedback: str | None = None) -> str:
        user_prompt = BASE_OPTIMIZATION_PROMPT.format(
            CATEGORY=category, TITLE=title, WORK=work, FEEDBACK=feedback or "None"
        )
        return self._ask(OPTIMIZER_SYSTEM_PROMPT, user_prompt, "optimized_prompt")

    def generate_reasoning(self, *, original_prompt: str, optimized_prompt: str) -> str:
        user_prompt = REASONING_USER_PROMPT.format(
            ORIGINAL_PROMPT=original_prompt, OPTIMIZED_PROMPT=optimized_prompt
        )
        return self._ask(REASONING_SYSTEM_PROMPT, user_prompt, "reasoning")

    def _ask(self, system_prompt: str, user_prompt: str, key: str) -> str:
        """Call the model and return the non-empty string at `key` of its JSON reply."""
        raw = self._complete(system_prompt=system_prompt, user_prompt=user_prompt)
        try:
            value = extract_json_object(raw).get(key)
        except ValueError as exc:
            raise ProviderError(f"{self.provider_name} returned malformed JSON.") from exc
        if not isinstance(value, str) or not value.strip():
            raise ProviderError(f"{self.provider_name} returned an invalid '{key}'.")
        return normalize_text(value)

    @abstractmethod
    def _complete(self, *, system_prompt: str, user_prompt: str) -> str:
        """Return the raw text completion from the underlying API."""
