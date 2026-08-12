"""Export payload service implementation.

This module provides ExportService, which formats optimized prompt results into
plain text (.txt) and JSON (.json) byte streams for Streamlit download buttons.
"""

from __future__ import annotations

import json
from typing import Any

from openai_prompt_optimizer.utils.helpers import timestamped_filename


class ExportService:
    """Service responsible for generating export payloads and filenames."""

    def txt_payload(self, optimized_prompt: str) -> bytes:
        """Encode optimized prompt text into UTF-8 bytes for text file download.

        Args:
            optimized_prompt: Final optimized prompt string.

        Returns:
            bytes: Encoded byte array for download button.
        """
        return optimized_prompt.encode("utf-8")

    def json_payload(self, data: dict[str, Any]) -> bytes:
        """Format and serialize dictionary payload into formatted JSON UTF-8 bytes.

        Args:
            data: Dictionary representation of FinalResponse object.

        Returns:
            bytes: Encoded JSON byte array for download button.
        """
        return json.dumps(data, indent=2, ensure_ascii=False, default=str).encode("utf-8")

    def filename(self, extension: str) -> str:
        """Generate timestamped filename for file downloads.

        Args:
            extension: File extension without dot ('txt' or 'json').

        Returns:
            str: Timestamped filename (e.g., 'optimized_prompt_20260807_120000.txt').
        """
        return timestamped_filename("optimized_prompt", extension)
