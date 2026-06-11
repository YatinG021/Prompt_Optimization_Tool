from __future__ import annotations

from openai_prompt_optimizer.schemas import HistoryItem
from openai_prompt_optimizer.utils.helpers import now_timestamp, prompt_preview


class HistoryService:
    def __init__(self, max_items: int = 5) -> None:
        self.max_items = max_items

    def add_item(
        self,
        history: list[dict],
        *,
        original_prompt: str,
        category: str,
        optimized_prompt: str,
    ) -> list[dict]:
        item = HistoryItem(
            timestamp=now_timestamp(),
            category=category,
            original_preview=prompt_preview(original_prompt),
            optimized_prompt=optimized_prompt,
        )
        updated = [item.model_dump(), *history]
        return updated[: self.max_items]
