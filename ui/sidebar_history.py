"""Streamlit UI sidebar history component implementation.

This module provides render_sidebar_history, rendering an expandable list of previous
prompt optimization runs in the Streamlit left sidebar.
"""

from __future__ import annotations

from datetime import datetime

import streamlit as st


def render_sidebar_history(history: list[dict]) -> None:
    """Render list of recent prompt optimization runs in Streamlit sidebar.

    Args:
        history: List of history item dictionaries retrieved from session state.
    """
    with st.sidebar:
        st.title("History")
        
        # Display fallback text when history list is empty
        if not history:
            st.caption("Your last 5 optimized prompts will appear here.")
            return

        # Render expander component for each history item entry
        for item in history:
            timestamp = item.get("timestamp")
            # Format timestamp string depending on object type
            if isinstance(timestamp, datetime):
                timestamp_text = timestamp.strftime("%Y-%m-%d %H:%M")
            else:
                timestamp_text = str(timestamp)

            # Create expander showing category and timestamp header
            with st.expander(f"{item.get('category', 'Prompt')} | {timestamp_text}"):
                st.caption(item.get("original_preview", ""))
                st.code(item.get("optimized_prompt", ""), language="markdown")
