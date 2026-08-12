"""Session history management service implementation.

This module provides HistoryService, which formats new prompt run items and maintains
a fixed-size list of recent prompt optimization history in Streamlit session state.
"""

from __future__ import annotations

from openai_prompt_optimizer.schemas import HistoryItem
from openai_prompt_optimizer.utils.helpers import now_timestamp, prompt_preview


class HistoryService:
    """Service responsible for managing historical prompt optimization runs in session state.

    Attributes:
        max_items: Maximum number of history entries to retain.
    """

    def __init__(self, max_items: int = 5) -> None:
        """Initialize HistoryService with maximum history size constraint.

        Args:
            max_items: Maximum items kept in history list. Defaults to 5.
        """
        self.max_items = max_items

    def add_item(
        self,
        history: list[dict],
        *,
        original_prompt: str,
        category: str,
        optimized_prompt: str,
    ) -> list[dict]:
        """Prepend new optimization run entry to history list and enforce max items limit.

        Args:
            history: Existing list of history item dictionaries from session state.
            original_prompt: User original prompt text.
            category: Detected prompt domain category.
            optimized_prompt: Final optimized prompt text.

        Returns:
            list[dict]: Updated list of history item dictionaries capped at max_items.
        """
        # Create typed HistoryItem pydantic model instance
        item = HistoryItem(
            timestamp=now_timestamp(),
            category=category,
            original_preview=prompt_preview(original_prompt),
            optimized_prompt=optimized_prompt,
        )
        
        # Prepend new serialized item to existing history list
        updated = [item.model_dump(), *history]
        
        # Slice list to enforce maximum items retention limit
        return updated[: self.max_items]
