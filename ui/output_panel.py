"""Right column: metrics, optimized prompt, before/after, reasoning, exports."""

from __future__ import annotations

import html

import streamlit as st

from openai_prompt_optimizer.schemas import FinalResponse
from openai_prompt_optimizer.services.export_service import ExportService


def render_output_panel(result: FinalResponse | None, original: str, export_service: ExportService) -> None:
    st.markdown("#### 🚀 Optimized result")

    if result is None:
        st.markdown(
            "<div class='empty'>Your optimized prompt will appear here.<br>"
            "Pick a provider, write a prompt, and hit <b>Optimize</b>.</div>",
            unsafe_allow_html=True,
        )
        return

    valid = result.validation_status == "VALID"
    c1, c2, c3 = st.columns(3)
    c1.metric("Category", result.category)
    c2.metric("Provider", result.provider, result.model, delta_color="off")
    c3.metric(
        "Validation",
        "✅ Passed" if valid else "⚠️ Best effort",
        f"{result.attempts} attempt{'s' * (result.attempts > 1)}",
        delta_color="off",
    )

    optimized_tab, compare_tab = st.tabs(["Optimized prompt", "Before vs after"])
    with optimized_tab:
        st.code(result.optimized_prompt, language="markdown", wrap_lines=True)
    with compare_tab:
        before, after = st.columns(2)
        before.caption(f"Before · {len(original.split())} words")
        before.code(original or "—", language="markdown", wrap_lines=True)
        after.caption(f"After · {len(result.optimized_prompt.split())} words")
        after.code(result.optimized_prompt, language="markdown", wrap_lines=True)

    st.markdown(
        f"<div class='reasoning'><b>💡 Why it's better</b><br>{html.escape(result.reasoning)}</div>",
        unsafe_allow_html=True,
    )

    txt, js = st.columns(2)
    txt.download_button(
        "⬇️ Download TXT",
        export_service.txt_payload(result.optimized_prompt),
        file_name=export_service.filename("txt"),
        mime="text/plain",
        use_container_width=True,
    )
    js.download_button(
        "⬇️ Download JSON",
        export_service.json_payload(result.model_dump()),
        file_name=export_service.filename("json"),
        mime="application/json",
        use_container_width=True,
    )
