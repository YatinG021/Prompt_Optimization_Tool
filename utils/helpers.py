"""Utility helper functions for text normalization, JSON extraction, and timestamping.

This module provides common helper utilities used throughout the application.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Any


def now_timestamp() -> datetime:
    """Get current datetime timestamp.

    Returns:
        datetime: Current local datetime instance.
    """
    return datetime.now()


def prompt_preview(prompt: str, limit: int = 90) -> str:
    """Generate a truncated single-line preview string from prompt text.

    Args:
        prompt: Raw prompt text.
        limit: Maximum character length for preview. Defaults to 90.

    Returns:
        str: Cleaned and truncated preview string with trailing ellipsis if truncated.
    """
    cleaned = " ".join(prompt.split())
    if len(cleaned) <= limit:
        return cleaned
    return f"{cleaned[: limit - 3]}..."


def infer_title(prompt: str) -> str:
    """Infer short title header from first sentence/line of prompt text.

    Args:
        prompt: Raw prompt text.

    Returns:
        str: Title-cased short string (up to 8 words).
    """
    cleaned = " ".join(prompt.strip().split())
    if not cleaned:
        return "Untitled Prompt"
    title = cleaned.split(".")[0].split("?")[0].strip()
    words = title.split()[:8]
    return " ".join(words).title()


def extract_json_object(text: str) -> dict[str, Any]:
    """Parse JSON object dictionary from raw string response.

    Uses json.loads first, falling back to regex regex match for '{...}' if markdown tags surround JSON.

    Args:
        text: Raw text response from LLM provider.

    Returns:
        dict[str, Any]: Extracted dictionary.

    Raises:
        ValueError: If no valid JSON object can be extracted.
    """
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Regex search for json structure enclosing curly braces
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise ValueError("LLM response did not contain a JSON object.")
        return json.loads(match.group(0))


def normalize_text(text: str) -> str:
    """Strip trailing whitespace from lines and normalize multiline text.

    Args:
        text: Input text string.

    Returns:
        str: Normalized text string.
    """
    lines = [line.rstrip() for line in text.strip().splitlines()]
    return "\n".join(lines).strip()


def word_count(text: str) -> int:
    """Count words in a text string.

    Args:
        text: Input text string.

    Returns:
        int: Number of matched word tokens.
    """
    return len(re.findall(r"\b\w+\b", text))


def timestamped_filename(prefix: str, extension: str) -> str:
    """Generate timestamped filename string.

    Args:
        prefix: Filename prefix string (e.g. 'optimized_prompt').
        extension: File extension without dot ('txt', 'json').

    Returns:
        str: Formatted filename string.
    """
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{stamp}.{extension}"
