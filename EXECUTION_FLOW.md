# Project Execution Flow

## 1. High-Level Architecture Overview

The **OpenAI Prompt Optimizer** is built on a multi-layered, provider-independent agentic architecture with a Streamlit frontend UI. The system separates responsibilities across five main layers:

1. **User Interface Layer (`app.py`, `ui/`):** Manages user inputs, interactive elements, CSS layout styling, session state, and output rendering (category badges, code blocks, reasoning callout boxes, download buttons).
2. **Service Orchestration Layer (`services/`):** Coordinates multi-agent workflows (`PromptService`), maintains session history (`HistoryService`), and formats export payloads (`ExportService`).
3. **Agent Layer (`agents/`):** Encapsulates single-responsibility domain agents:
   - `PromptCategoryAnalyzerAgent`: Classifies prompt domain using keyword heuristics.
   - `PromptOptimizationAgent`: Formats context and requests prompt enhancement from LLMs.
   - `ValidationAgent`: Evaluates prompt quality against structural heuristics.
   - `ReasoningAgent`: Explains prompt improvements in plain language.
   - `ResponseAgent`: Packages normalized final results.
4. **Provider Adapter Layer (`providers/`):** Provides a standardized abstract adapter interface (`BaseLLMProvider`) with concrete implementations for OpenAI, Anthropic Claude, and Google Gemini APIs created via `ProviderFactory`.
5. **Configuration & Data Layer (`config/`, `schemas.py`, `utils/`):** Manages Pydantic data contracts, environment variables, system/user prompt templates, JSON parsing helpers, and logging.

---

## 2. Overall Execution Sequence Diagram

```text
Application Start
↓
app.py
↓
main()
↓
init_state() & apply_styles()
↓
render_sidebar_history()
↓
render_header()
↓
render_input_panel()
↓
Optimize Button Clicked
↓
PromptService.optimize(prompt, provider_choice)
↓
ProviderFactory.create(provider_choice)
↓
AnalyzerAgent.run(prompt)
↓
PromptRunContext Created
↓
PromptOptimizationAgent.run(context)
↓
BaseLLMProvider.optimize_prompt() → Concrete Provider (_complete)
↓
ValidationAgent.run(optimized_prompt)
↓
[Decision Point: Validation Passed?]
├── NO (status == "REGENERATE" & attempt < max_validation_retries):
│   └── Append feedback to PromptRunContext → Loop back to PromptOptimizationAgent.run()
└── YES (status == "VALID") or Max Retries Exhausted:
    ↓
ReasoningAgent.run(original_prompt, optimized_prompt)
↓
ResponseAgent.run(category, optimized_prompt, reasoning, provider, model, validation_status)
↓
HistoryService.add_item() → Saved to st.session_state.history
↓
render_output_panel(result, export_service)
↓
[User Option: Download TXT / Download JSON]
↓
ExportService.txt_payload() / ExportService.json_payload()
↓
Final Output Displayed
```

---

## 3. Decision Points & Conditional Logic

1. **Provider Selection (`ProviderFactory.create`):**
   - If choice is `"OpenAI"`, `"Anthropic"`, or `"Gemini"`, instantiate the matching adapter.
   - If choice is `"Auto Select Best Model"`, inspect environment variables in priority order: `OPENAI_API_KEY` → `ANTHROPIC_API_KEY` → `GEMINI_API_KEY / GOOGLE_API_KEY`. If none are configured, raise `ProviderError`.

2. **Validation Retry Loop (`PromptService.optimize`):**
   - Run up to `max_validation_retries + 1` iterations (default max retries = 2, total attempts = 3).
   - If `ValidationAgent.run()` returns `status == "VALID"`, break loop immediately.
   - If `status == "REGENERATE"`, attach issue feedback to `context.feedback` and retry optimization.

3. **Gemini SDK & Model Fallback Chain (`GeminiProvider._complete`):**
   - Try `google.genai` SDK first; if missing, fall back to `google.generativeai`.
   - Iterate through candidate models (`gemini_model` primary + `gemini_fallback_models`).
   - If transient 503/429/high-demand error occurs, retry with exponential backoff up to `provider_max_retries` per model before moving to the next fallback model.

4. **Reasoning Agent Fallback (`ReasoningAgent.run`):**
   - Attempt LLM call `generate_reasoning()`. If `ProviderError` exception occurs, substitute `FALLBACK_REASONING` text.
   - If resulting explanation exceeds 50 words, truncate string to 50 words.

---

## 4. Per-File Detailed Specifications

### File: `app.py`
- **Purpose:** Entry point for Streamlit application. Configures layout, injects CSS, manages session state, renders side-by-side input/output panels, and handles top-level execution errors.
- **Important Classes:** None (script level).
- **Important Functions:** `main()`, `init_state()`, `apply_styles()`, `render_header()`, `clear_input()`, `get_prompt_service()`, `get_history_service()`, `get_export_service()`.
- **Who calls this file:** Streamlit CLI (`streamlit run app.py` or `python -m streamlit run app.py`).
- **Which files it calls:** `schemas.py`, `config/settings.py`, `providers/base_provider.py`, `services/prompt_service.py`, `services/history_service.py`, `services/export_service.py`, `ui/input_panel.py`, `ui/output_panel.py`, `ui/sidebar_history.py`.
- **Execution Order:** 1 (First file loaded).
- **Possible Failure Points:** Module import errors if `sys.path` is misconfigured; unhandled exceptions during agent optimization workflow.
- **Returned Objects:** Streamlit DOM rendering side-effects.

### File: `schemas.py`
- **Purpose:** Central definition of all typed Pydantic models and data contracts.
- **Important Classes:** `CategoryResult`, `OptimizationDraft`, `ValidationResult`, `FinalResponse`, `HistoryItem`, `PromptRunContext`.
- **Important Functions:** None (data models).
- **Who calls this file:** `app.py`, `agents/*`, `services/*`, `ui/*`, `providers/*`.
- **Which files it calls:** None (standard library `datetime`, `typing`, `pydantic`).
- **Execution Order:** Loaded during package imports.
- **Possible Failure Points:** Pydantic `ValidationError` if fields fail type constraints.
- **Returned Objects:** Instantiated data model objects.

### File: `config/settings.py`
- **Purpose:** Manages application settings, default model names, retry parameters, and API keys loaded from environment variables or `.env`.
- **Important Classes:** `AppSettings`.
- **Important Functions:** `get_settings()`.
- **Who calls this file:** `providers/provider_factory.py`, `providers/base_provider.py`, `services/prompt_service.py`.
- **Which files it calls:** `dotenv` (optional).
- **Execution Order:** Initialized when service components request settings.
- **Possible Failure Points:** Missing environment keys; invalid integer/float casting for env variables.
- **Returned Objects:** `AppSettings` instance.

### File: `config/prompts.py`
- **Purpose:** Stores raw prompt templates for Optimization and Reasoning agents.
- **Important Classes:** None.
- **Important Functions:** None (constant string templates).
- **Who calls this file:** `providers/base_provider.py`.
- **Which files it calls:** None.
- **Execution Order:** Loaded during provider initialization.
- **Possible Failure Points:** Key mismatch in `.format()` placeholders.
- **Returned Objects:** Raw string templates (`OPTIMIZER_SYSTEM_PROMPT`, `BASE_OPTIMIZATION_PROMPT`, etc.).

### File: `providers/base_provider.py`
- **Purpose:** Abstract Base Class (`BaseLLMProvider`) defining prompt optimization and reasoning generation workflows, prompt template formatting, JSON extraction, and text normalization.
- **Important Classes:** `BaseLLMProvider`, `ProviderError`.
- **Important Functions:** `optimize_prompt()`, `generate_reasoning()`, `_complete()` (abstract).
- **Who calls this file:** `agents/optimizer_agent.py`, `agents/reasoning_agent.py`, `services/prompt_service.py`.
- **Which files it calls:** `config/prompts.py`, `utils/helpers.py`.
- **Execution Order:** Called when `PromptOptimizationAgent` or `ReasoningAgent` executes.
- **Possible Failure Points:** LLM JSON extraction failure (`extract_json_object`); missing or empty `optimized_prompt` / `reasoning` key in LLM response.
- **Returned Objects:** Normalized prompt string (`str`), reasoning string (`str`).

### File: `providers/provider_factory.py`
- **Purpose:** Instantiates the appropriate `BaseLLMProvider` concrete adapter based on explicit selection or auto-selection based on API key presence.
- **Important Classes:** `ProviderFactory`.
- **Important Functions:** `create()`, `_auto_select()`.
- **Who calls this file:** `services/prompt_service.py`.
- **Which files it calls:** `config/settings.py`, `providers/base_provider.py`, `providers/openai_provider.py`, `providers/anthropic_provider.py`, `providers/gemini_provider.py`.
- **Execution Order:** Called at the start of `PromptService.optimize()`.
- **Possible Failure Points:** `ProviderError` raised if no API keys are found during auto-selection.
- **Returned Objects:** Instance of `OpenAIProvider`, `AnthropicProvider`, or `GeminiProvider`.

### File: `providers/openai_provider.py`
- **Purpose:** OpenAI API client adapter implementing `_complete()` method for OpenAI chat completion endpoints.
- **Important Classes:** `OpenAIProvider`.
- **Important Functions:** `__init__()`, `_complete()`.
- **Who calls this file:** `providers/provider_factory.py`.
- **Which files it calls:** `config/settings.py`, `providers/base_provider.py`, `openai` SDK.
- **Execution Order:** Called during LLM completion step if OpenAI is active provider.
- **Possible Failure Points:** Missing `openai` SDK package; invalid API key; network timeout or rate limits.
- **Returned Objects:** Raw output text string (`str`).

### File: `providers/anthropic_provider.py`
- **Purpose:** Anthropic Claude API client adapter implementing `_complete()` method for Anthropic messages endpoints.
- **Important Classes:** `AnthropicProvider`.
- **Important Functions:** `__init__()`, `_complete()`.
- **Who calls this file:** `providers/provider_factory.py`.
- **Which files it calls:** `config/settings.py`, `providers/base_provider.py`, `anthropic` SDK.
- **Execution Order:** Called during LLM completion step if Anthropic is active provider.
- **Possible Failure Points:** Missing `anthropic` SDK package; invalid API key; API errors.
- **Returned Objects:** Raw output text string (`str`).

### File: `providers/gemini_provider.py`
- **Purpose:** Google Gemini API client adapter supporting `google.genai` (with legacy fallback), model candidate fallback chains, and exponential backoff retries.
- **Important Classes:** `GeminiProvider`.
- **Important Functions:** `__init__()`, `_complete()`, `_model_candidates()`, `_generate_with_retries()`, `_is_retryable()`, `_should_try_next_model()`, `_friendly_error()`.
- **Who calls this file:** `providers/provider_factory.py`.
- **Which files it calls:** `config/settings.py`, `providers/base_provider.py`, `google.genai` SDK / `google.generativeai` SDK.
- **Execution Order:** Called during LLM completion step if Gemini is active provider.
- **Possible Failure Points:** Missing Gemini SDK; invalid API key; all fallback candidate models failing after retries.
- **Returned Objects:** Raw output text string (`str`).

### File: `agents/analyzer_agent.py`
- **Purpose:** Classifies user prompt into domain categories using keyword scoring.
- **Important Classes:** `PromptCategoryAnalyzerAgent`.
- **Important Functions:** `run()`.
- **Who calls this file:** `services/prompt_service.py`.
- **Which files it calls:** `schemas.py`.
- **Execution Order:** Called first in optimization workflow.
- **Possible Failure Points:** None (pure keyword fallback defaults to 'General Purpose').
- **Returned Objects:** `CategoryResult` instance.

### File: `agents/optimizer_agent.py`
- **Purpose:** Agent wrapper delegating prompt optimization requests to active provider adapter.
- **Important Classes:** `PromptOptimizationAgent`.
- **Important Functions:** `run()`.
- **Who calls this file:** `services/prompt_service.py`.
- **Which files it calls:** `schemas.py`, `providers/base_provider.py`.
- **Execution Order:** Called inside `PromptService` validation retry loop.
- **Possible Failure Points:** Propagates `ProviderError` if LLM call fails.
- **Returned Objects:** `OptimizationDraft` instance.

### File: `agents/validation_agent.py`
- **Purpose:** Evaluates draft prompt quality against length, structure, role, output format, and constraint heuristics.
- **Important Classes:** `ValidationAgent`.
- **Important Functions:** `run()`.
- **Who calls this file:** `services/prompt_service.py`.
- **Which files it calls:** `schemas.py`.
- **Execution Order:** Called after each `PromptOptimizationAgent.run()` execution in retry loop.
- **Possible Failure Points:** None (rule-based evaluation).
- **Returned Objects:** `ValidationResult` instance (`status="VALID"` or `"REGENERATE"`).

### File: `agents/reasoning_agent.py`
- **Purpose:** Explains prompt improvements in simple, non-technical language with static fallback.
- **Important Classes:** `ReasoningAgent`.
- **Important Functions:** `run()`.
- **Who calls this file:** `services/prompt_service.py`.
- **Which files it calls:** `providers/base_provider.py`, `utils/helpers.py`.
- **Execution Order:** Called after prompt optimization passes validation.
- **Possible Failure Points:** LLM exception is safely caught and substituted with `FALLBACK_REASONING`.
- **Returned Objects:** Explanation string (`str`) capped at 50 words.

### File: `agents/response_agent.py`
- **Purpose:** Assembles final normalized response payload.
- **Important Classes:** `ResponseAgent`.
- **Important Functions:** `run()`.
- **Who calls this file:** `services/prompt_service.py`.
- **Which files it calls:** `schemas.py`, `utils/helpers.py`.
- **Execution Order:** Called last in `PromptService.optimize()`.
- **Possible Failure Points:** None.
- **Returned Objects:** `FinalResponse` instance.

### File: `services/prompt_service.py`
- **Purpose:** Central workflow orchestrator executing agent steps and validation retries.
- **Important Classes:** `PromptService`.
- **Important Functions:** `optimize()`.
- **Who calls this file:** `app.py`.
- **Which files it calls:** `config/settings.py`, `providers/provider_factory.py`, `agents/*`, `schemas.py`, `utils/helpers.py`, `utils/logger.py`.
- **Execution Order:** Called when user clicks "Optimize Prompt".
- **Possible Failure Points:** Raises `ValueError` for empty prompts; raises `ProviderError` if provider or retry attempts fail.
- **Returned Objects:** `FinalResponse` instance.

### File: `services/history_service.py`
- **Purpose:** Formats and prepends history entries in Streamlit session state, enforcing max history item limits.
- **Important Classes:** `HistoryService`.
- **Important Functions:** `add_item()`.
- **Who calls this file:** `app.py`.
- **Which files it calls:** `schemas.py`, `utils/helpers.py`.
- **Execution Order:** Called after `PromptService.optimize()` completes.
- **Possible Failure Points:** None.
- **Returned Objects:** Updated list of history item dictionaries (`list[dict]`).

### File: `services/export_service.py`
- **Purpose:** Formats output text and JSON payloads into byte streams for file download buttons.
- **Important Classes:** `ExportService`.
- **Important Functions:** `txt_payload()`, `json_payload()`, `filename()`.
- **Who calls this file:** `app.py`, `ui/output_panel.py`.
- **Which files it calls:** `utils/helpers.py`.
- **Execution Order:** Called when `output_panel.py` renders download buttons.
- **Possible Failure Points:** JSON serialization error if unparseable types exist.
- **Returned Objects:** Payload `bytes`, filename `str`.

### File: `ui/input_panel.py`
- **Purpose:** Renders left panel: LLM provider selectbox, text area input, character counter, and Optimize/Clear buttons.
- **Important Classes:** None.
- **Important Functions:** `render_input_panel()`.
- **Who calls this file:** `app.py`.
- **Which files it calls:** `config/settings.py`.
- **Execution Order:** Rendered inside main container left column.
- **Possible Failure Points:** None.
- **Returned Objects:** Tuple `(prompt: str, provider_choice: ProviderChoice, optimize_clicked: bool)`.

### File: `ui/output_panel.py`
- **Purpose:** Renders right panel: category pill, code block, reasoning box, provider metadata, and download buttons.
- **Important Classes:** None.
- **Important Functions:** `render_output_panel()`.
- **Who calls this file:** `app.py`.
- **Which files it calls:** `schemas.py`, `services/export_service.py`.
- **Execution Order:** Rendered inside main container right column.
- **Possible Failure Points:** None.
- **Returned Objects:** Streamlit rendering side-effects.

### File: `ui/sidebar_history.py`
- **Purpose:** Renders expandable history entries in Streamlit left sidebar.
- **Important Classes:** None.
- **Important Functions:** `render_sidebar_history()`.
- **Who calls this file:** `app.py`.
- **Which files it calls:** None.
- **Execution Order:** Rendered before main container panels.
- **Possible Failure Points:** None.
- **Returned Objects:** Streamlit sidebar rendering side-effects.

### File: `utils/helpers.py`
- **Purpose:** Pure utility functions for timestamps, text truncation, title inference, JSON parsing, word counting, and filename formatting.
- **Important Classes:** None.
- **Important Functions:** `now_timestamp()`, `prompt_preview()`, `infer_title()`, `extract_json_object()`, `normalize_text()`, `word_count()`, `timestamped_filename()`.
- **Who calls this file:** `providers/base_provider.py`, `agents/reasoning_agent.py`, `agents/response_agent.py`, `services/*`.
- **Which files it calls:** None (standard library `json`, `re`, `datetime`).
- **Execution Order:** Called on demand by agents and services.
- **Possible Failure Points:** `extract_json_object` raises `ValueError` if text lacks JSON `{...}`.
- **Returned Objects:** Formatted strings, datetimes, ints, or parsed dictionaries.

### File: `utils/logger.py`
- **Purpose:** Configures standard python logger for tracking lifecycle events.
- **Important Classes:** None.
- **Important Functions:** `get_logger()`.
- **Who calls this file:** `services/prompt_service.py`.
- **Which files it calls:** Standard library `logging`.
- **Execution Order:** Initialized during `PromptService` instantiation.
- **Possible Failure Points:** None.
- **Returned Objects:** `logging.Logger` instance.

---

## 5. Complete Function Call Transition

Below is the step-by-step function call chain executed when a user enters a prompt and clicks **"Optimize Prompt"**:

```text
1. User interacts with Streamlit UI
   └── app.main()
       ├── app.init_state()
       ├── app.apply_styles()
       ├── ui.sidebar_history.render_sidebar_history(st.session_state.history)
       ├── app.render_header()
       ├── ui.input_panel.render_input_panel(on_clear=clear_input)
       │   └── Returns: (prompt, provider_choice, optimize_clicked=True)
       │
2. User clicks "Optimize Prompt" (optimize_clicked == True)
   └── app.main() calls prompt_service.optimize(prompt, provider_choice)
       │
       ├── Step 2.1: Input Validation
       │   └── Checks prompt.strip() != "" (Raises ValueError if empty)
       │
       ├── Step 2.2: Provider Creation
       │   └── providers.provider_factory.ProviderFactory.create(provider_choice)
       │       └── If "Auto Select": ProviderFactory._auto_select()
       │       └── Returns: concrete provider instance (e.g. OpenAIProvider)
       │
       ├── Step 2.3: Category Classification
       │   └── agents.analyzer_agent.PromptCategoryAnalyzerAgent.run(prompt)
       │       └── Returns: CategoryResult(category="Marketing")
       │
       ├── Step 2.4: Build Context & Title Inference
       │   └── utils.helpers.infer_title(prompt)
       │   └── Instantiate schemas.PromptRunContext(original_prompt, category, title, work)
       │
       ├── Step 2.5: Optimization & Validation Retry Loop (Attempt 1 to max_validation_retries + 1)
       │   │
       │   ├── [Loop Iteration 1]
       │   │   ├── agents.optimizer_agent.PromptOptimizationAgent.run(context)
       │   │   │   └── provider.optimize_prompt(original_prompt, category, title, work, feedback)
       │   │   │       ├── Formats config.prompts.BASE_OPTIMIZATION_PROMPT
       │   │   │       ├── Calls provider._complete(system_prompt, user_prompt)
       │   │   │       │   └── OpenAIProvider._complete() / AnthropicProvider._complete() / GeminiProvider._complete()
       │   │   │       ├── utils.helpers.extract_json_object(response_text)
       │   │   │       └── utils.helpers.normalize_text(optimized_prompt)
       │   │   │       └── Returns: OptimizationDraft(optimized_prompt="...")
       │   │   │
       │   │   ├── agents.validation_agent.ValidationAgent.run(draft.optimized_prompt)
       │   │   │   └── Checks heuristics (length > 30 words, structure, role, output format, constraints)
       │   │   │   └── Returns: ValidationResult(status="VALID" or "REGENERATE", feedback="...")
       │   │   │
       │   │   └── If status == "VALID":
       │   │       └── Break retry loop
       │   │   └── If status == "REGENERATE" and attempt < max_validation_retries:
       │   │       └── Update context.feedback = validation.feedback → Proceed to Iteration 2
       │   │
       │   └── Step 2.6: Reasoning Generation
       │       └── agents.reasoning_agent.ReasoningAgent.run(original_prompt, optimized_prompt)
       │           ├── provider.generate_reasoning(original_prompt, optimized_prompt)
       │           │   ├── Formats config.prompts.REASONING_USER_PROMPT
       │           │   ├── Calls provider._complete(system_prompt, user_prompt)
       │           │   └── utils.helpers.extract_json_object(response)
       │           ├── On ProviderError: Uses ReasoningAgent.FALLBACK_REASONING
       │           └── Truncates to max 50 words via utils.helpers.word_count()
       │           └── Returns: reasoning string
       │
       └── Step 2.7: Response Assembly
           └── agents.response_agent.ResponseAgent.run(...)
               └── Returns: schemas.FinalResponse object
               
3. Session State Update & History Storage
   └── app.main() receives result
       ├── st.session_state.result = result
       └── services.history_service.HistoryService.add_item(...)
           ├── utils.helpers.now_timestamp()
           ├── utils.helpers.prompt_preview(prompt)
           ├── Prepend item to history list
           └── Slice to max 5 items
           └── Returns: updated history list -> saved to st.session_state.history

4. Render Results UI
   └── app.main() calls ui.output_panel.render_output_panel(result, export_service)
       ├── Displays detected category pill
       ├── Displays optimized prompt code block
       ├── Displays AI reasoning callout box
       ├── Displays provider / model / validation metadata
       └── Renders Download TXT & Download JSON buttons
           ├── On TXT Click: export_service.txt_payload() -> bytes
           └── On JSON Click: export_service.json_payload() -> bytes
```

---

## 6. Detailed Transition & Exception Handling Matrix

| Stage | Trigger / Precondition | Exception Handling / Fallback | Output / Next Transition |
|---|---|---|---|
| **Input Check** | User clicks "Optimize Prompt" | If `prompt.strip() == ""`, raise `ValueError("Prompt cannot be empty.")` caught by `app.py` → `st.error()` | Proceeds to Provider Creation |
| **Provider Selection** | `ProviderFactory.create(choice)` | If `"Auto Select"` and no API keys exist in env, raise `ProviderError` caught by `app.py` → `st.error()` | Returns active `BaseLLMProvider` |
| **LLM Execution** | `provider._complete()` | If SDK missing (`ModuleNotFoundError`) or API call fails, raise `ProviderError` | Caught by `app.py` or `ReasoningAgent` |
| **Gemini LLM Call** | `GeminiProvider._complete()` | Retries with exponential backoff on transient errors (503, 429). If persistent failure, tries next model in `model_candidates` | Returns generated text string |
| **Validation Check** | `ValidationAgent.run()` | If validation fails (`"REGENERATE"`), stores feedback in `context.feedback` and re-runs `optimizer_agent.run()` up to `max_validation_retries` | Returns `ValidationResult` |
| **Reasoning Generation** | `ReasoningAgent.run()` | If `ProviderError` occurs during LLM reasoning call, catches exception and uses `FALLBACK_REASONING` | Returns <= 50 word explanation string |
| **Export Generation** | User clicks Download | Encodes strings into UTF-8 byte stream payload for Streamlit download buttons | Downloads `.txt` or `.json` file |
