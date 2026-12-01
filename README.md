# ✨ Prompt Optimizer

A Streamlit app that turns a rough prompt into a structured, high-quality prompt using a small pipeline of agents. Works with **OpenAI**, **Anthropic** or **Google Gemini**.

**What you get:** the detected category, the optimized prompt, a before/after comparison, a short explanation of what improved, and TXT/JSON export. The last 5 runs stay in the sidebar.

## Execution flow

```mermaid
flowchart TD
    U([User enters prompt<br/>and picks a provider]) --> APP[app.py<br/>Streamlit UI]
    APP --> PS[PromptService.optimize]
    PS --> E{Prompt empty?}
    E -- yes --> ERR1[/Show error/]
    E -- no --> PF[ProviderFactory.create]
    PF --> K{Provider choice}
    K -- OpenAI / Anthropic / Gemini --> P[Selected provider]
    K -- Auto Select --> AUTO[First provider with an API key<br/>OpenAI → Anthropic → Gemini]
    AUTO --> P
    AUTO -. no keys .-> ERR2[/ProviderError shown in UI/]
    P --> AN[Analyzer Agent<br/>keyword-based category, no LLM call]
    AN --> OPT[Optimizer Agent<br/>LLM call → optimized_prompt JSON]
    OPT --> VAL{Validation Agent<br/>role · structure · constraints<br/>output format · length}
    VAL -- REGENERATE<br/>and retries left --> FB[Add validation feedback<br/>to context] --> OPT
    VAL -- VALID or retries used up --> RS[Reasoning Agent<br/>LLM call → 50-word explanation<br/>static fallback on failure]
    RS --> RA[Response Agent<br/>builds FinalResponse]
    RA --> HS[HistoryService<br/>keep last 5 runs]
    RA --> OUT[Output panel<br/>metrics · prompt · before/after · reasoning]
    OUT --> EX[ExportService<br/>TXT / JSON download]
```

A run makes **2–4 LLM calls**: 1–3 optimize calls (one per attempt) plus 1 reasoning call. Gemini also retries busy errors (429/503) with backoff and moves through a fallback model list.

## Architecture

| Layer | Folder | Responsibility |
|---|---|---|
| UI | `app.py`, `ui/` | Layout, input, results, history sidebar, live progress |
| Services | `services/` | `PromptService` runs the pipeline; history and export helpers |
| Agents | `agents/` | Analyzer, Optimizer, Validation, Reasoning, Response. They don't depend on any one provider |
| Providers | `providers/` | `BaseLLMProvider` handles prompt formatting and JSON parsing; each adapter only implements `_complete()` |
| Config & data | `config/`, `schemas.py`, `utils/` | Env settings, prompt templates, Pydantic models, helpers |

To add a provider, subclass `BaseLLMProvider`, implement `_complete()`, and register it in `PROVIDERS` in `provider_factory.py`.

## Setup

```bash
cd openai_prompt_optimizer
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # add at least one API key
```

## Run & test

From the folder that **contains** `openai_prompt_optimizer/`:

```bash
streamlit run openai_prompt_optimizer/app.py
python -m pytest openai_prompt_optimizer/tests
```

Tests use a fake provider and make no network calls.

## Configuration

| Variable | Default |
|---|---|
| `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` / `GEMINI_API_KEY` (or `GOOGLE_API_KEY`) | — |
| `OPENAI_MODEL` | `gpt-4o` |
| `ANTHROPIC_MODEL` | `claude-3-5-sonnet-latest` |
| `GEMINI_MODEL` | `gemini-2.5-flash` |
| `GEMINI_FALLBACK_MODELS` | `gemini-2.0-flash,gemini-1.5-flash` |
| `PROVIDER_MAX_RETRIES` / `PROVIDER_RETRY_BACKOFF_SECONDS` | `3` / `1.5` |

## License

MIT
