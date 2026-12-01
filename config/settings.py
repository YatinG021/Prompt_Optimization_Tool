"""Environment-driven application settings."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Literal, Optional

from dotenv import load_dotenv
from pydantic import BaseModel

ProviderChoice = Literal["Auto Select Best Model", "OpenAI", "Anthropic", "Gemini"]
PROVIDER_OPTIONS: list[ProviderChoice] = ["Auto Select Best Model", "OpenAI", "Anthropic", "Gemini"]


class AppSettings(BaseModel):
    max_history_items: int = 5
    max_validation_retries: int = 2

    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None

    openai_model: str = "gpt-4o"
    anthropic_model: str = "claude-3-5-sonnet-latest"
    gemini_model: str = "gemini-2.5-flash"
    gemini_fallback_models: tuple[str, ...] = ("gemini-2.0-flash", "gemini-1.5-flash")

    provider_max_retries: int = 3
    provider_retry_backoff_seconds: float = 1.5


@lru_cache
def get_settings() -> AppSettings:
    load_dotenv()
    env = os.getenv
    fallbacks = env("GEMINI_FALLBACK_MODELS")
    overrides = {
        "openai_api_key": env("OPENAI_API_KEY"),
        "anthropic_api_key": env("ANTHROPIC_API_KEY"),
        "gemini_api_key": env("GEMINI_API_KEY") or env("GOOGLE_API_KEY"),
        "openai_model": env("OPENAI_MODEL"),
        "anthropic_model": env("ANTHROPIC_MODEL"),
        "gemini_model": env("GEMINI_MODEL"),
        "gemini_fallback_models": tuple(m.strip() for m in fallbacks.split(",") if m.strip()) if fallbacks else None,
        "provider_max_retries": env("PROVIDER_MAX_RETRIES"),
        "provider_retry_backoff_seconds": env("PROVIDER_RETRY_BACKOFF_SECONDS"),
    }
    return AppSettings(**{k: v for k, v in overrides.items() if v is not None})
