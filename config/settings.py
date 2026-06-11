from __future__ import annotations

import os
from functools import lru_cache
from typing import Literal, Optional

from pydantic import BaseModel, Field

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:  # pragma: no cover - optional convenience dependency
    load_dotenv = None


ProviderChoice = Literal["Auto Select Best Model", "OpenAI", "Anthropic", "Gemini"]


class AppSettings(BaseModel):
    app_name: str = "Prompt Optimizer Tool"
    max_history_items: int = 5
    max_validation_retries: int = 2

    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None

    openai_model: str = Field(default="gpt-4o")
    anthropic_model: str = Field(default="claude-3-5-sonnet-latest")
    gemini_model: str = Field(default="gemini-1.5-pro")
    gemini_fallback_models: tuple[str, ...] = Field(
        default=("gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash")
    )
    provider_max_retries: int = 3
    provider_retry_backoff_seconds: float = 1.5

    supported_openai_models: tuple[str, ...] = ("gpt-5.5", "gpt-5.4", "gpt-4o")
    supported_gemini_models: tuple[str, ...] = ("gemini-pro", "gemini-1.5-pro")


@lru_cache
def get_settings() -> AppSettings:
    if load_dotenv:
        load_dotenv()

    fallback_models = tuple(
        model.strip()
        for model in os.getenv(
            "GEMINI_FALLBACK_MODELS",
            "gemini-2.5-flash,gemini-2.0-flash,gemini-1.5-flash",
        ).split(",")
        if model.strip()
    )

    return AppSettings(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        gemini_api_key=os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o"),
        anthropic_model=os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest"),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-1.5-pro"),
        gemini_fallback_models=fallback_models,
        provider_max_retries=int(os.getenv("PROVIDER_MAX_RETRIES", "3")),
        provider_retry_backoff_seconds=float(os.getenv("PROVIDER_RETRY_BACKOFF_SECONDS", "1.5")),
    )
