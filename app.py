"""Streamlit UI (local). Run with:  streamlit run app.py"""

from __future__ import annotations

import html
import json
from dataclasses import asdict
from datetime import datetime

import streamlit as st

from llm import PROVIDERS, LLMError, available_providers
from pipeline import optimize

st.set_page_config(page_title="Prompt Optimizer", page_icon="✨", layout="wide")

EXAMPLES = {
    "Email": "Write a product launch email for our AI notes app aimed at startup founders.",
    "Code": "Build a Python FastAPI endpoint that uploads a CSV and returns summary stats.",
    "Resume": "Improve my resume bullet points for a data analyst job.",
}

CSS = """
<style>
.block-container { max-width: 1240px; padding-top: 2rem; }
.hero { background: linear-gradient(120deg, #4f46e5, #7c3aed 55%, #db2777);
        color: #fff; border-radius: 14px; padding: 26px 30px; margin-bottom: 20px; }
.hero h1 { color: #fff; font-size: 2rem; margin: 0 0 4px; padding: 0; }
.hero p { margin: 0 0 12px; opacity: .9; }
.hero span { display: inline-block; background: rgba(255,255,255,.18); border-radius: 999px;
             padding: 3px 11px; margin: 2px 4px 2px 0; font-size: .8rem; }
.keys { margin: -6px 0 10px; font-size: .8rem; }
.key { border-radius: 999px; padding: 2px 9px; margin-right: 6px; border: 1px solid; }
.key.on { color: #16a34a; border-color: rgba(22,163,74,.4); background: rgba(22,163,74,.08); }
.key.off { color: #9ca3af; border-color: rgba(156,163,175,.4); }
.reasoning { border-left: 4px solid #7c3aed; background: rgba(124,58,237,.08);
             border-radius: 8px; padding: 12px 16px; margin: 12px 0; line-height: 1.55; }
.empty { text-align: center; padding: 70px 20px; opacity: .6; border: 2px dashed rgba(128,128,128,.3);
         border-radius: 12px; }
[data-testid="stMetricValue"] { font-size: 1.15rem; }
</style>
<div class="hero">
  <h1>✨ Prompt Optimizer</h1>
  <p>Turn rough ideas into structured, high-performing prompts for any LLM.</p>
  <span>1 · Categorize</span><span>2 · Optimize</span><span>3 · Validate</span>
  <span>4 · Explain</span><span>5 · Export</span>
</div>
"""


def set_prompt(text: str) -> None:
    st.session_state.prompt = text


def clear() -> None:
    st.session_state.update(prompt="", result=None, original="")


def input_panel() -> tuple[str, str, bool]:
    st.markdown("#### ✍️ Your prompt")
    provider = st.selectbox("LLM provider", ["Auto", *PROVIDERS],
                            help="Auto uses the first provider with an API key: OpenAI → Anthropic → Gemini.")
    ready = available_providers()
    badges = "".join(
        f"<span class='key {'on' if p in ready else 'off'}'>{'●' if p in ready else '○'} {p}</span>"
        for p in PROVIDERS
    )
    st.markdown(f"<div class='keys'>{badges}</div>", unsafe_allow_html=True)

    prompt = st.text_area("Prompt", key="prompt", height=240, label_visibility="collapsed",
                          placeholder="Describe what you want the AI to do…")
    st.caption(f"{len(prompt.split())} words · {len(prompt)} characters")

    st.caption("Try an example:")
    for col, (label, text) in zip(st.columns(len(EXAMPLES)), EXAMPLES.items()):
        col.button(label, on_click=set_prompt, args=(text,), use_container_width=True)

    go, reset = st.columns([2, 1])
    clicked = go.button("✨ Optimize Prompt", type="primary", use_container_width=True,
                        disabled=not prompt.strip())
    reset.button("Clear", on_click=clear, use_container_width=True)
    return prompt, provider, clicked


def output_panel() -> None:
    st.markdown("#### 🚀 Optimized result")
    result, original = st.session_state.result, st.session_state.original
    if result is None:
        st.markdown("<div class='empty'>Your optimized prompt will appear here.<br>"
                    "Pick a provider, write a prompt, and hit <b>Optimize</b>.</div>", unsafe_allow_html=True)
        return

    c1, c2, c3 = st.columns(3)
    c1.metric("Category", result.category)
    c2.metric("Provider", result.provider, result.model, delta_color="off")
    c3.metric("Validation", "✅ Passed" if result.passed_validation else "⚠️ Best effort",
              f"{result.attempts} attempt{'s' * (result.attempts > 1)}", delta_color="off")

    tab1, tab2 = st.tabs(["Optimized prompt", "Before vs after"])
    tab1.code(result.optimized_prompt, language="markdown", wrap_lines=True)
    before, after = tab2.columns(2)
    before.caption(f"Before · {len(original.split())} words")
    before.code(original, language="markdown", wrap_lines=True)
    after.caption(f"After · {len(result.optimized_prompt.split())} words")
    after.code(result.optimized_prompt, language="markdown", wrap_lines=True)

    st.markdown(f"<div class='reasoning'><b>💡 Why it's better</b><br>{html.escape(result.reasoning)}</div>",
                unsafe_allow_html=True)

    stamp = f"{datetime.now():%Y%m%d_%H%M%S}"
    txt, js = st.columns(2)
    txt.download_button("⬇️ Download TXT", result.optimized_prompt, f"optimized_prompt_{stamp}.txt",
                        use_container_width=True)
    js.download_button("⬇️ Download JSON", json.dumps(asdict(result), indent=2), f"optimized_prompt_{stamp}.json",
                       mime="application/json", use_container_width=True)


def history_sidebar() -> None:
    with st.sidebar:
        st.markdown("### 🕘 History")
        if not st.session_state.history:
            st.caption("Your last 5 optimized prompts will appear here.")
            return
        for item in st.session_state.history:
            with st.expander(f"{item['category']} · {item['time']}"):
                st.caption(item["original"][:90])
                st.code(item["optimized"], language="markdown", wrap_lines=True)
        if st.button("Clear history", use_container_width=True):
            st.session_state.history = []
            st.rerun()


def main() -> None:
    for key, default in {"prompt": "", "result": None, "original": "", "history": []}.items():
        st.session_state.setdefault(key, default)
    st.markdown(CSS, unsafe_allow_html=True)

    left, right = st.columns(2, gap="large")
    with left, st.container(border=True):
        prompt, provider, clicked = input_panel()

    if clicked:
        with left, st.status("Agents at work…", expanded=True) as status:
            try:
                result = optimize(prompt, provider, on_step=st.write)
                st.session_state.update(result=result, original=prompt)
                st.session_state.history = [
                    {"category": result.category, "time": f"{datetime.now():%H:%M}",
                     "original": prompt, "optimized": result.optimized_prompt},
                    *st.session_state.history,
                ][:5]
                status.update(label="Done", state="complete", expanded=False)
            except (LLMError, ValueError) as exc:
                status.update(label="Failed", state="error")
                st.error(str(exc))

    with right, st.container(border=True):
        output_panel()

    history_sidebar()  # last, so a run that just finished shows up immediately


main()
