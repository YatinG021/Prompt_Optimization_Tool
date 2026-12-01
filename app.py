"""Streamlit entry point: wires UI components to the PromptService pipeline."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

# Allow `streamlit run openai_prompt_optimizer/app.py` from the parent folder.
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from openai_prompt_optimizer.config.settings import get_settings  # noqa: E402
from openai_prompt_optimizer.providers.base_provider import ProviderError  # noqa: E402
from openai_prompt_optimizer.providers.provider_factory import ProviderFactory  # noqa: E402
from openai_prompt_optimizer.services.export_service import ExportService  # noqa: E402
from openai_prompt_optimizer.services.history_service import HistoryService  # noqa: E402
from openai_prompt_optimizer.services.prompt_service import PromptService  # noqa: E402
from openai_prompt_optimizer.ui.input_panel import render_input_panel  # noqa: E402
from openai_prompt_optimizer.ui.output_panel import render_output_panel  # noqa: E402
from openai_prompt_optimizer.ui.sidebar_history import render_sidebar_history  # noqa: E402
from openai_prompt_optimizer.utils.logger import configure_logging  # noqa: E402

st.set_page_config(page_title="Prompt Optimizer", page_icon="✨", layout="wide")

CSS = """
<style>
.block-container { max-width: 1240px; padding-top: 2rem; }
.hero { background: linear-gradient(120deg, #4f46e5, #7c3aed 55%, #db2777);
        color: #fff; border-radius: 14px; padding: 26px 30px; margin-bottom: 20px; }
.hero h1 { color: #fff; font-size: 2rem; margin: 0 0 4px; padding: 0; }
.hero p { margin: 0 0 12px; opacity: .9; }
.hero .flow span { display: inline-block; background: rgba(255,255,255,.18); border-radius: 999px;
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
"""

HERO = """
<div class="hero">
  <h1>✨ Prompt Optimizer</h1>
  <p>Turn rough ideas into structured, high-performing prompts for any LLM.</p>
  <div class="flow"><span>1 · Analyze</span><span>2 · Optimize</span><span>3 · Validate</span>
  <span>4 · Explain</span><span>5 · Export</span></div>
</div>
"""


@st.cache_resource
def get_services() -> tuple[PromptService, HistoryService, ExportService, ProviderFactory]:
    configure_logging()
    settings = get_settings()
    factory = ProviderFactory(settings)
    return (
        PromptService(settings=settings, provider_factory=factory),
        HistoryService(settings.max_history_items),
        ExportService(),
        factory,
    )


def clear_input() -> None:
    st.session_state.update(user_prompt="", result=None, result_prompt="")


def main() -> None:
    for key, default in {"user_prompt": "", "result": None, "result_prompt": "", "history": []}.items():
        st.session_state.setdefault(key, default)

    prompt_service, history_service, export_service, factory = get_services()
    st.markdown(CSS + HERO, unsafe_allow_html=True)

    left, right = st.columns(2, gap="large")
    with left, st.container(border=True):
        prompt, provider_choice, optimize_clicked = render_input_panel(clear_input, factory.available())

    if optimize_clicked:
        with left, st.status("Agents at work…", expanded=True) as status:
            try:
                result = prompt_service.optimize(prompt=prompt, provider_choice=provider_choice, on_step=st.write)
                st.session_state.update(result=result, result_prompt=prompt)
                st.session_state.history = history_service.add_item(
                    st.session_state.history,
                    original_prompt=prompt,
                    category=result.category,
                    optimized_prompt=result.optimized_prompt,
                )
                status.update(label="Done", state="complete", expanded=False)
            except (ProviderError, ValueError) as exc:
                status.update(label="Failed", state="error")
                st.error(str(exc))
            except Exception as exc:  # noqa: BLE001
                status.update(label="Failed", state="error")
                st.error(f"Unexpected error: {exc}")

    with right, st.container(border=True):
        render_output_panel(st.session_state.result, st.session_state.result_prompt, export_service)

    # Rendered last so a run that just finished already appears in the list.
    render_sidebar_history(st.session_state.history)


if __name__ == "__main__":
    main()
