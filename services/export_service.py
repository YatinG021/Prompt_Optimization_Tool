"""Builds TXT / JSON download payloads."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any


class ExportService:
    def txt_payload(self, optimized_prompt: str) -> bytes:
        return optimized_prompt.encode("utf-8")

    def json_payload(self, data: dict[str, Any]) -> bytes:
        return json.dumps(data, indent=2, ensure_ascii=False, default=str).encode("utf-8")

    def filename(self, extension: str) -> str:
        return f"optimized_prompt_{datetime.now():%Y%m%d_%H%M%S}.{extension}"
