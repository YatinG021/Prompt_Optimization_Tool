from __future__ import annotations

from datetime import datetime

import streamlit as st


def render_sidebar_history(history: list[dict]) -> None:
    with st.sidebar:
        st.title("History")
        if not history:
            st.caption("Your last 5 optimized prompts will appear here.")
            return

        for item in history:
            timestamp = item.get("timestamp")
            if isinstance(timestamp, datetime):
                timestamp_text = timestamp.strftime("%Y-%m-%d %H:%M")
            else:
                timestamp_text = str(timestamp)

            with st.expander(f"{item.get('category', 'Prompt')} | {timestamp_text}"):
                st.caption(item.get("original_preview", ""))
                st.code(item.get("optimized_prompt", ""), language="markdown")
