"""Left column: provider picker, prompt box, example prompts, actions."""

from __future__ import annotations

from typing import Callable

import streamlit as st

from openai_prompt_optimizer.config.settings import PROVIDER_OPTIONS, ProviderChoice

EXAMPLES = {
    "Email": "Write a product launch email for our AI notes app aimed at startup founders.",
    "Code": "Build a Python FastAPI endpoint that uploads a CSV and returns summary stats.",
    "Resume": "Improve my resume bullet points for a data analyst job.",
}


def _use_example(text: str) -> None:
    st.session_state.user_prompt = text


def render_input_panel(on_clear: Callable[[], None], available: list[str]) -> tuple[str, ProviderChoice, bool]:
    st.markdown("#### ✍️ Your prompt")

    provider_choice = st.selectbox(
        "LLM provider",
        PROVIDER_OPTIONS,
        help="Auto Select uses the first configured key in this order: OpenAI → Anthropic → Gemini.",
    )
    badges = " ".join(
        f"<span class='key {'on' if p in available else 'off'}'>{'●' if p in available else '○'} {p}</span>"
        for p in PROVIDER_OPTIONS[1:]
    )
    st.markdown(f"<div class='keys'>{badges}</div>", unsafe_allow_html=True)

    prompt = st.text_area(
        "Prompt",
        key="user_prompt",
        height=240,
        label_visibility="collapsed",
        placeholder="Describe what you want the AI to do…",
    )
    st.caption(f"{len(prompt.split())} words · {len(prompt)} characters")

    st.caption("Try an example:")
    for col, (label, text) in zip(st.columns(len(EXAMPLES)), EXAMPLES.items()):
        col.button(label, on_click=_use_example, args=(text,), use_container_width=True)

    go, clear = st.columns([2, 1])
    optimize_clicked = go.button(
        "✨ Optimize Prompt", type="primary", use_container_width=True, disabled=not prompt.strip()
    )
    clear.button("Clear", on_click=on_clear, use_container_width=True)
    return prompt, provider_choice, optimize_clicked
