from __future__ import annotations

import html

import streamlit as st

from openai_prompt_optimizer.schemas import FinalResponse
from openai_prompt_optimizer.services.export_service import ExportService


def render_output_panel(result: FinalResponse | None, export_service: ExportService) -> None:
    st.subheader("Results")

    if result is None:
        st.info("Enter a prompt and click Optimize Prompt.")
        return

    st.markdown("**Detected Category**")
    st.markdown(f"<div class='category-pill'>{html.escape(result.category)}</div>", unsafe_allow_html=True)

    st.markdown("**Optimized Prompt**")
    st.code(result.optimized_prompt, language="markdown")
    st.caption("Use the copy icon in the code block to copy the optimized prompt.")

    st.markdown("**AI Reasoning**")
    st.markdown(f"<div class='reasoning-box'>{html.escape(result.reasoning)}</div>", unsafe_allow_html=True)

    st.markdown("**Provider**")
    st.caption(f"{result.provider} | {result.model} | Validation: {result.validation_status}")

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
