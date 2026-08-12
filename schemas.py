"""Pydantic data schemas and contracts for the Prompt Optimizer application.

This module defines all shared data models used across agents, service layers,
and UI components to ensure strict typing and standardized data contracts.
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

# Type alias representing validation status outcomes
ValidationStatus = Literal["VALID", "REGENERATE"]


class CategoryResult(BaseModel):
    """Data model representing category classification output from AnalyzerAgent.

    Attributes:
        category: Detected prompt domain category (e.g. 'Coding', 'Marketing').
    """

    category: str


class OptimizationDraft(BaseModel):
    """Data model representing draft optimized prompt output from PromptOptimizationAgent.

    Attributes:
        optimized_prompt: The enhanced prompt text returned by the LLM provider.
    """

    optimized_prompt: str


class ValidationResult(BaseModel):
    """Data model representing quality validation assessment from ValidationAgent.

    Attributes:
        status: Status indicating whether prompt is 'VALID' or requires 'REGENERATE'.
        feedback: Aggregated feedback message explaining missing signals or issues.
        issues: List of specific heuristic validation issue descriptions.
    """

    status: ValidationStatus
    feedback: str = ""
    issues: list[str] = Field(default_factory=list)


class FinalResponse(BaseModel):
    """Data model representing complete final result payload for UI rendering and export.

    Attributes:
        category: Final prompt category.
        optimized_prompt: Final validated optimized prompt text.
        reasoning: Short non-technical explanation of prompt improvements.
        provider: Name of LLM provider used (e.g. 'OpenAI', 'Anthropic', 'Gemini').
        model: Specific LLM model identifier used for generation.
        validation_status: Final validation state outcome ('VALID' or 'REGENERATE').
    """

    category: str
    optimized_prompt: str
    reasoning: str
    provider: str
    model: str
    validation_status: ValidationStatus


class HistoryItem(BaseModel):
    """Data model representing a single prompt run entry in session history.

    Attributes:
        timestamp: Datetime when prompt optimization run was completed.
        category: Detected prompt category.
        original_preview: Truncated preview snippet of user's original prompt.
        optimized_prompt: Full optimized prompt text.
    """

    timestamp: datetime
    category: str
    original_preview: str
    optimized_prompt: str


class PromptRunContext(BaseModel):
    """Data model encapsulating context passed to PromptOptimizationAgent across retry iterations.

    Attributes:
        original_prompt: Original raw prompt text provided by user.
        category: Detected prompt category.
        title: Inferred title header for context grounding.
        work: Original prompt work content.
        feedback: Feedback instructions from previous validation attempt (if retrying).
    """

    original_prompt: str
    category: str
    title: str
    work: str
    feedback: Optional[str] = None
