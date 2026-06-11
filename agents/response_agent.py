from __future__ import annotations

from openai_prompt_optimizer.schemas import FinalResponse
from openai_prompt_optimizer.utils.helpers import normalize_text


class ResponseAgent:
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
        return FinalResponse(
            category=category,
            optimized_prompt=normalize_text(optimized_prompt),
            reasoning=normalize_text(reasoning),
            provider=provider,
            model=model,
            validation_status=validation_status,  # type: ignore[arg-type]
        )
