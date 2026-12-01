"""Small text / JSON helpers."""

from __future__ import annotations

import json
import re
from typing import Any


def prompt_preview(prompt: str, limit: int = 90) -> str:
    cleaned = " ".join(prompt.split())
    return cleaned if len(cleaned) <= limit else f"{cleaned[: limit - 3]}..."


def infer_title(prompt: str) -> str:
    """Title-case the first sentence of the prompt, capped at 8 words."""
    first = re.split(r"[.?]", " ".join(prompt.split()), maxsplit=1)[0]
    return " ".join(first.split()[:8]).title() or "Untitled Prompt"


def extract_json_object(text: str) -> dict[str, Any]:
    """Parse a JSON object, tolerating markdown fences or prose around it. Raises ValueError."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise ValueError("LLM response did not contain a JSON object.") from None
        return json.loads(match.group(0))


def normalize_text(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.strip().splitlines()).strip()
