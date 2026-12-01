"""Packages the final, normalized result for the UI and exports."""

from __future__ import annotations

from openai_prompt_optimizer.schemas import FinalResponse
from openai_prompt_optimizer.utils.helpers import normalize_text


class ResponseAgent:
    def run(self, **fields) -> FinalResponse:  # noqa: ANN003
        fields["optimized_prompt"] = normalize_text(fields["optimized_prompt"])
        fields["reasoning"] = normalize_text(fields["reasoning"])
        return FinalResponse(**fields)
