"""Response agent implementation.

This module provides ResponseAgent, which packages final prompt optimization results
into a structured FinalResponse Pydantic instance.
"""

from __future__ import annotations

from openai_prompt_optimizer.schemas import FinalResponse
from openai_prompt_optimizer.utils.helpers import normalize_text


class ResponseAgent:
    """Agent responsible for assembling and normalizing the final output payload."""

    def run(
        self,
        *,
        category: str,
        optimized_prompt: str,
        reasoning: str,
        provider: str,
        model: str,
        validation_status: str,
    ) -> FinalResponse:
        """Assemble FinalResponse object with normalized text fields.

        Args:
            category: Detected prompt category.
            optimized_prompt: Optimized prompt text.
            reasoning: Explanation reasoning text.
            provider: Name of LLM provider used.
            model: Name of LLM model used.
            validation_status: Final validation outcome status ('VALID' or 'REGENERATE').

        Returns:
            FinalResponse: Validated output model ready for UI consumption.
        """
        return FinalResponse(
            category=category,
            optimized_prompt=normalize_text(optimized_prompt),
            reasoning=normalize_text(reasoning),
            provider=provider,
            model=model,
            validation_status=validation_status,  # type: ignore[arg-type]
        )
