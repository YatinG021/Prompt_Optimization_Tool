"""Configuration settings and environment variable management for Prompt Optimizer.

This module defines AppSettings using Pydantic, loading environment variables,
defining default parameters for providers, models, retries, and caching settings.
"""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Literal, Optional

from pydantic import BaseModel, Field

# Safely import python-dotenv if available to load environment variables from .env
try:
    from dotenv import load_dotenv
except ModuleNotFoundError:  # pragma: no cover - optional convenience dependency
    load_dotenv = None

# Type alias for allowed LLM provider dropdown selection options in UI
ProviderChoice = Literal["Auto Select Best Model", "OpenAI", "Anthropic", "Gemini"]


class AppSettings(BaseModel):
    """Application settings schema containing API keys, model selections, and retry limits.

    Attributes:
        app_name: Name of application.
        max_history_items: Maximum items saved in session history.
        max_validation_retries: Maximum validation retry attempts before returning result.
        openai_api_key: Optional OpenAI API key from environment.
        anthropic_api_key: Optional Anthropic API key from environment.
        gemini_api_key: Optional Google Gemini / Google API key from environment.
        openai_model: Default OpenAI model identifier.
        anthropic_model: Default Anthropic model identifier.
        gemini_model: Default Google Gemini model identifier.
        gemini_fallback_models: Fallback model sequence for Gemini API calls.
        provider_max_retries: Maximum HTTP retry count per provider call.
        provider_retry_backoff_seconds: Exponential backoff delay factor in seconds.
        supported_openai_models: Tuple of supported OpenAI models.
        supported_gemini_models: Tuple of supported Gemini models.
    """

    app_name: str = "Prompt Optimizer Tool"
    max_history_items: int = 5
    max_validation_retries: int = 2

    # Provider API keys retrieved from environment variables
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None

    # LLM default model names
    openai_model: str = Field(default="gpt-4o")
    anthropic_model: str = Field(default="claude-3-5-sonnet-latest")
    gemini_model: str = Field(default="gemini-1.5-pro")
    gemini_fallback_models: tuple[str, ...] = Field(
        default=("gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash")
    )
    
    # Provider-level network retry policies
    provider_max_retries: int = 3
    provider_retry_backoff_seconds: float = 1.5

    # Static tuples of supported model names
    supported_openai_models: tuple[str, ...] = ("gpt-5.5", "gpt-5.4", "gpt-4o")
    supported_gemini_models: tuple[str, ...] = ("gemini-pro", "gemini-1.5-pro")


@lru_cache
def get_settings() -> AppSettings:
    """Retrieve or initialize cached AppSettings populated from environment variables.

    Reads environment configuration using dotenv if present, parses custom
    fallback models, API keys, and retry settings.

    Returns:
        AppSettings: Populated application configuration instance.
    """
    # Load environment variables from local .env file if dotenv is available
    if load_dotenv:
        load_dotenv()

    # Parse comma-separated list of Gemini fallback models from env or use defaults
    fallback_models = tuple(
        model.strip()
        for model in os.getenv(
            "GEMINI_FALLBACK_MODELS",
            "gemini-2.5-flash,gemini-2.0-flash,gemini-1.5-flash",
        ).split(",")
        if model.strip()
    )

    # Return constructed AppSettings instance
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
