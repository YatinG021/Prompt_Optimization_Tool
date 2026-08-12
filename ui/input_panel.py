"""Streamlit UI input panel component implementation.

This module provides render_input_panel, rendering the left UI column containing provider selection,
prompt text input area, character count caption, and submit/clear action buttons.
"""

from __future__ import annotations

import streamlit as st

from openai_prompt_optimizer.config.settings import ProviderChoice

# List of provider selection options displayed in Streamlit selectbox
PROVIDER_OPTIONS: list[ProviderChoice] = ["Auto Select Best Model", "OpenAI", "Anthropic", "Gemini"]


def render_input_panel(on_clear) -> tuple[str, ProviderChoice, bool]:
    """Render prompt input text area, provider choice dropdown, and action buttons.

    Args:
        on_clear: Callable callback function invoked when user clicks 'Clear'.

    Returns:
        tuple[str, ProviderChoice, bool]: A 3-tuple containing:
            - prompt (str): Text prompt entered by user.
            - provider_choice (ProviderChoice): Selected provider choice string.
            - optimize_clicked (bool): True if 'Optimize Prompt' button was clicked.
    """
    st.subheader("User Input")

    # Render provider selection dropdown selectbox
    provider_choice = st.selectbox(
        "LLM Provider",
        PROVIDER_OPTIONS,
        index=0,
        help="Auto Select uses the first configured API key in this order: OpenAI, Anthropic, Gemini.",
    )

    # Render multiline prompt input text area bound to session state key 'user_prompt'
    prompt = st.text_area(
        "Enter your prompt",
        key="user_prompt",
        height=280,
        placeholder="Example: Write a better prompt for generating a product launch email for startup founders.",
    )
    st.caption(f"{len(prompt)} characters")

    # Render side-by-side action buttons: Optimize Prompt and Clear
    col_1, col_2 = st.columns(2)
    with col_1:
        optimize_clicked = st.button("Optimize Prompt", type="primary", use_container_width=True)
    with col_2:
        st.button("Clear", on_click=on_clear, use_container_width=True)

    return prompt, provider_choice, optimize_clicked
