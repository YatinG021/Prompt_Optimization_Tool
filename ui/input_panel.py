from __future__ import annotations

import streamlit as st

from openai_prompt_optimizer.config.settings import ProviderChoice


PROVIDER_OPTIONS: list[ProviderChoice] = ["Auto Select Best Model", "OpenAI", "Anthropic", "Gemini"]


def render_input_panel(on_clear) -> tuple[str, ProviderChoice, bool]:
    st.subheader("User Input")

    provider_choice = st.selectbox(
        "LLM Provider",
        PROVIDER_OPTIONS,
        index=0,
        help="Auto Select uses the first configured API key in this order: OpenAI, Anthropic, Gemini.",
    )

    prompt = st.text_area(
        "Enter your prompt",
        key="user_prompt",
        height=280,
        placeholder="Example: Write a better prompt for generating a product launch email for startup founders.",
    )
    st.caption(f"{len(prompt)} characters")

    col_1, col_2 = st.columns(2)
    with col_1:
        optimize_clicked = st.button("Optimize Prompt", type="primary", use_container_width=True)
    with col_2:
        st.button("Clear", on_click=on_clear, use_container_width=True)

    return prompt, provider_choice, optimize_clicked
