"""Shared Pydantic contracts used by agents, services and UI."""

from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

ValidationStatus = Literal["VALID", "REGENERATE"]


class CategoryResult(BaseModel):
    category: str


class OptimizationDraft(BaseModel):
    optimized_prompt: str


class ValidationResult(BaseModel):
    status: ValidationStatus
    feedback: str = ""
    issues: list[str] = Field(default_factory=list)


class PromptRunContext(BaseModel):
    original_prompt: str
    category: str
    title: str
    work: str
    feedback: Optional[str] = None


class FinalResponse(BaseModel):
    category: str
    optimized_prompt: str
    reasoning: str
    provider: str
    model: str
    validation_status: ValidationStatus
    attempts: int = 1


class HistoryItem(BaseModel):
    timestamp: datetime
    category: str
    original_preview: str
    optimized_prompt: str
