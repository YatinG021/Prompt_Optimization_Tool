from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Any


def now_timestamp() -> datetime:
    return datetime.now()


def prompt_preview(prompt: str, limit: int = 90) -> str:
    cleaned = " ".join(prompt.split())
    if len(cleaned) <= limit:
        return cleaned
    return f"{cleaned[: limit - 3]}..."


def infer_title(prompt: str) -> str:
    cleaned = " ".join(prompt.strip().split())
    if not cleaned:
        return "Untitled Prompt"
    title = cleaned.split(".")[0].split("?")[0].strip()
    words = title.split()[:8]
    return " ".join(words).title()


def extract_json_object(text: str) -> dict[str, Any]:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise ValueError("LLM response did not contain a JSON object.")
        return json.loads(match.group(0))


def normalize_text(text: str) -> str:
    lines = [line.rstrip() for line in text.strip().splitlines()]
    return "\n".join(lines).strip()


def word_count(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text))


def timestamped_filename(prefix: str, extension: str) -> str:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{stamp}.{extension}"
