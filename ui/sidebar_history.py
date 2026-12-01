"""Sidebar list of recent runs."""

from __future__ import annotations

import streamlit as st


def render_sidebar_history(history: list[dict]) -> None:
    with st.sidebar:
        st.markdown("### 🕘 History")
        if not history:
            st.caption("Your last 5 optimized prompts will appear here.")
            return

        for item in history:
            with st.expander(f"{item['category']} · {item['timestamp']:%H:%M}"):
                st.caption(item["original_preview"])
                st.code(item["optimized_prompt"], language="markdown", wrap_lines=True)

        if st.button("Clear history", use_container_width=True):
            st.session_state.history = []
            st.rerun()
