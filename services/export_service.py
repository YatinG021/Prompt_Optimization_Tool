from __future__ import annotations

import json
from typing import Any

from openai_prompt_optimizer.utils.helpers import timestamped_filename


class ExportService:
    def txt_payload(self, optimized_prompt: str) -> bytes:
        return optimized_prompt.encode("utf-8")

    def json_payload(self, data: dict[str, Any]) -> bytes:
        return json.dumps(data, indent=2, ensure_ascii=False, default=str).encode("utf-8")

    def filename(self, extension: str) -> str:
        return timestamped_filename("optimized_prompt", extension)
