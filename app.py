"""Main application entry point for the OpenAI Prompt Optimizer web interface.

This module initializes Streamlit page configurations, applies custom CSS styles,
manages session state, and orchestrates the user interface interaction with
the underlying multi-agent prompt optimization service layer.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import streamlit as st

# Dynamically resolve root project directory and prepend to Python sys.path
# to ensure package imports like openai_prompt_optimizer resolution work correctly.
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from openai_prompt_optimizer.providers.base_provider import ProviderError
from openai_prompt_optimizer.services.export_service import ExportService
from openai_prompt_optimizer.services.history_service import HistoryService
from openai_prompt_optimizer.services.prompt_service import PromptService
from openai_prompt_optimizer.ui.input_panel import render_input_panel
from openai_prompt_optimizer.ui.output_panel import render_output_panel
from openai_prompt_optimizer.ui.sidebar_history import render_sidebar_history


# Configure initial Streamlit web page metadata and layout structure
st.set_page_config(
    page_title="OpenAI Prompt Optimizer",
    page_icon="PO",
    layout="wide",
)


def init_state() -> None:
    """Initialize default state variables within Streamlit's session state object.

    Ensures that keys for user input, optimization results, and run history
    exist prior to UI component rendering.
    """
    defaults: dict[str, Any] = {
        "user_prompt": "",
        "result": None,
        "history": [],
    }
    # Loop over default keys and initialize missing state entries
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def apply_styles() -> None:
    """Inject custom CSS rules into the Streamlit application DOM.

    Applies modern styling for panels, typography, status pills, text areas,
    and download buttons to elevate the aesthetic quality of the UI.
    """
    st.markdown(
        """
        <style>
        .stApp {
            background: #f6f7fb;
            color: #111827;
        }
        .main .block-container {
            max-width: 1180px;
            padding-top: 28px;
            padding-bottom: 40px;
        }
        .header {
            background: #ffffff;
            border: 1px solid #d9dee8;
            border-radius: 8px;
            padding: 22px 24px;
            margin-bottom: 18px;
        }
        .header h1 {
            font-size: 32px;
            margin: 0 0 6px 0;
            color: #111827;
        }
        .header p {
            margin: 0;
            color: #4b5563;
            font-size: 16px;
        }
        .panel {
            background: #ffffff;
            border: 1px solid #d9dee8;
            border-radius: 8px;
            padding: 18px;
            margin-bottom: 16px;
        }
        .category-pill {
            display: inline-block;
            background: #e0f2fe;
            color: #075985;
            border: 1px solid #7dd3fc;
            border-radius: 6px;
            padding: 8px 12px;
            font-weight: 700;
            margin-bottom: 14px;
        }
        .reasoning-box {
            background: #f0fdf4;
            color: #14532d;
            border: 1px solid #86efac;
            border-radius: 8px;
            padding: 14px;
            line-height: 1.55;
            margin-bottom: 12px;
        }
        div[data-testid="stTextArea"] textarea {
            border-radius: 8px;
            line-height: 1.5;
            font-size: 15px;
        }
        div[data-testid="stButton"] button,
        div[data-testid="stDownloadButton"] button {
            border-radius: 8px;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    """Render the application top header banner with title and tagline."""
    st.markdown(
        """
        <div class="header">
            <h1>OpenAI Prompt Optimizer</h1>
            <p>Transform ordinary prompts into powerful AI-ready prompts.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def clear_input() -> None:
    """Clear prompt text and reset optimization result in session state.

    This function serves as a callback when the user clicks the 'Clear' button.
    """
    st.session_state.user_prompt = ""
    st.session_state.result = None


@st.cache_resource
def get_prompt_service() -> PromptService:
    """Retrieve or initialize a cached singleton instance of PromptService.

    Returns:
        PromptService: Core workflow orchestrator instance.
    """
    return PromptService()


@st.cache_resource
def get_history_service() -> HistoryService:
    """Retrieve or initialize a cached singleton instance of HistoryService.

    Returns:
        HistoryService: Service responsible for managing session history items.
    """
    return HistoryService()


@st.cache_resource
def get_export_service() -> ExportService:
    """Retrieve or initialize a cached singleton instance of ExportService.

    Returns:
        ExportService: Service responsible for generating export payloads.
    """
    return ExportService()


def main() -> None:
    """Main execution function for building and running the Streamlit app lifecycle.

    Handles layout structure, widget rendering, event triggers on submission,
    invokes backend services, catches errors, and renders optimization output.
    """
    # Initialize application state variables and custom CSS formatting
    init_state()
    apply_styles()
    
    # Render left sidebar displaying historical prompt optimization runs
    render_sidebar_history(st.session_state.history)
    
    # Render top header section
    render_header()

    # Instantiate cached service layers
    prompt_service = get_prompt_service()
    history_service = get_history_service()
    export_service = get_export_service()

    # Create a 2-column wide layout grid for side-by-side Input and Output panels
    left_col, right_col = st.columns([1, 1], gap="large")

    # Render left panel: User prompt input text area and controls
    with left_col:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        prompt, provider_choice, optimize_clicked = render_input_panel(on_clear=clear_input)
        st.markdown("</div>", unsafe_allow_html=True)

    # Process prompt optimization workflow upon user click event
    if optimize_clicked:
        try:
            # Display loading spinner while multi-agent workflow executes
            with st.spinner("Agents are analyzing and optimizing your prompt..."):
                # Execute multi-agent prompt optimization workflow
                result = prompt_service.optimize(prompt=prompt, provider_choice=provider_choice)
                
                # Store latest final result in session state
                st.session_state.result = result
                
                # Prepend new optimization result to history list
                st.session_state.history = history_service.add_item(
                    st.session_state.history,
                    original_prompt=prompt,
                    category=result.category,
                    optimized_prompt=result.optimized_prompt,
                )
        except (ProviderError, ValueError) as exc:
            # Display expected provider runtime errors or input validation errors
            st.error(str(exc))
        except Exception as exc:
            # Catch and display any unhandled unexpected exceptions
            st.error(f"Unexpected error: {exc}")

    # Render right panel: Output view showing category, optimized prompt, reasoning, and export
    with right_col:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        render_output_panel(st.session_state.result, export_service)
        st.markdown("</div>", unsafe_allow_html=True)


# Execute main application when invoked directly
if __name__ == "__main__":
    main()
