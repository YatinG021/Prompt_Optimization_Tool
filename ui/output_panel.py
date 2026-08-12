"""Streamlit UI output panel component implementation.

This module provides render_output_panel, rendering the right UI column displaying
the detected prompt category pill, optimized prompt code block, reasoning callout box,
provider/model metadata, and TXT/JSON download buttons.
"""

from __future__ import annotations

import html

import streamlit as st

from openai_prompt_optimizer.schemas import FinalResponse
from openai_prompt_optimizer.services.export_service import ExportService


def render_output_panel(result: FinalResponse | None, export_service: ExportService) -> None:
    """Render optimization results, reasoning explanation, metadata, and export controls.

    Args:
        result: FinalResponse object containing prompt optimization results, or None if idle.
        export_service: ExportService instance for generating download payload bytes.
    """
    st.subheader("Results")

    # Display informative placeholder message when no result is available yet
    if result is None:
        st.info("Enter a prompt and click Optimize Prompt.")
        return

    # Render category badge pill
    st.markdown("**Detected Category**")
    st.markdown(f"<div class='category-pill'>{html.escape(result.category)}</div>", unsafe_allow_html=True)

    # Render optimized prompt in markdown code block with built-in copy button
    st.markdown("**Optimized Prompt**")
    st.code(result.optimized_prompt, language="markdown")
    st.caption("Use the copy icon in the code block to copy the optimized prompt.")

    # Render non-technical AI improvement reasoning callout box
    st.markdown("**AI Reasoning**")
    st.markdown(f"<div class='reasoning-box'>{html.escape(result.reasoning)}</div>", unsafe_allow_html=True)

    # Display provider name, model identifier, and validation status metadata
    st.markdown("**Provider**")
    st.caption(f"{result.provider} | {result.model} | Validation: {result.validation_status}")

    # Render side-by-side export download buttons for TXT and JSON
    st.markdown("**Export**")
    txt_col, json_col = st.columns(2)
    with txt_col:
        st.download_button(
            "Download TXT",
            data=export_service.txt_payload(result.optimized_prompt),
            file_name=export_service.filename("txt"),
            mime="text/plain",
            use_container_width=True,
        )
    with json_col:
        st.download_button(
            "Download JSON",
            data=export_service.json_payload(result.model_dump()),
            file_name=export_service.filename("json"),
            mime="application/json",
            use_container_width=True,
        )
