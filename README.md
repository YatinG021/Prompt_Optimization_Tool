# Prompt Optimizer Tool

A clean, agent-based Streamlit application that analyzes, optimizes, validates, explains, stores, and exports improved prompts using provider-independent LLM adapters.

## Architecture Diagram

```mermaid
flowchart LR
    UI["Streamlit UI"] --> PS["PromptService"]
    PS --> A["Prompt Category Analyzer Agent"]
    PS --> O["Prompt Optimization Agent"]
    PS --> V["Validation Agent"]
    PS --> R["Reasoning Agent"]
    PS --> OUT["Response Agent"]
    O --> P["Provider Interface"]
    R --> P
    P --> OPENAI["OpenAI Provider"]
    P --> ANTHROPIC["Anthropic Provider"]
    P --> GEMINI["Gemini Provider"]
    PS --> H["HistoryService"]
    OUT --> E["ExportService"]
```

## Agent Interaction Flow

```mermaid
flowchart TD
    START["User enters prompt"] --> CAT["Analyzer Agent detects category"]
    CAT --> OPT["Optimization Agent calls selected LLM provider"]
    OPT --> VAL["Validation Agent checks optimized prompt"]
    VAL -->|VALID| REASON["Reasoning Agent explains improvements"]
    VAL -->|REGENERATE, max 2 retries| OPT
    REASON --> RESP["Response Agent prepares final output"]
    RESP --> UI["Display results, save history, export"]
```

## Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit UI
    participant Service as PromptService
    participant Analyzer as Analyzer Agent
    participant Optimizer as Optimization Agent
    participant Provider as LLM Provider
    participant Validator as Validation Agent
    participant Reasoner as Reasoning Agent
    participant Response as Response Agent

    User->>UI: Enter prompt and click Optimize
    UI->>Service: optimize(prompt, provider_choice)
    Service->>Analyzer: run(prompt)
    Analyzer-->>Service: category
    Service->>Optimizer: run(context)
    Optimizer->>Provider: optimize_prompt(...)
    Provider-->>Optimizer: optimized_prompt
    Optimizer-->>Service: draft
    Service->>Validator: run(optimized_prompt)
    alt Regenerate
        Validator-->>Service: feedback
        Service->>Optimizer: run(context + feedback)
    end
    Service->>Reasoner: run(original, optimized)
    Reasoner->>Provider: generate_reasoning(...)
    Provider-->>Reasoner: reasoning
    Service->>Response: run(...)
    Response-->>UI: final result
    UI-->>User: Display optimized prompt
```

## Project Structure

```text
openai_prompt_optimizer/
├── app.py
├── agents/
│   ├── analyzer_agent.py
│   ├── optimizer_agent.py
│   ├── validation_agent.py
│   ├── response_agent.py
│   └── reasoning_agent.py
├── providers/
│   ├── base_provider.py
│   ├── openai_provider.py
│   ├── anthropic_provider.py
│   ├── gemini_provider.py
│   └── provider_factory.py
├── services/
│   ├── history_service.py
│   ├── export_service.py
│   └── prompt_service.py
├── ui/
│   ├── input_panel.py
│   ├── output_panel.py
│   └── sidebar_history.py
├── config/
│   ├── settings.py
│   └── prompts.py
├── utils/
│   ├── helpers.py
│   └── logger.py
├── tests/
├── schemas.py
├── requirements.txt
└── README.md
```

## Environment Variables

Create a `.env` file or export variables in your shell:

```bash
OPENAI_API_KEY=your_openai_key
OPENAI_MODEL=gpt-4o

ANTHROPIC_API_KEY=your_anthropic_key
ANTHROPIC_MODEL=claude-3-5-sonnet-latest

GEMINI_API_KEY=your_gemini_key
GEMINI_MODEL=gemini-3.5-flash
GEMINI_FALLBACK_MODELS=gemini-2.5-flash,gemini-2.0-flash,gemini-1.5-flash
PROVIDER_MAX_RETRIES=3
PROVIDER_RETRY_BACKOFF_SECONDS=1.5
```

`Auto Select Best Model` uses the first configured provider in this order: OpenAI, Anthropic, Gemini.

## Installation

```bash
uv venv .venv
uv pip install -r openai_prompt_optimizer/requirements.txt
```

## Run

From the project root:

```bash
.venv/bin/streamlit run openai_prompt_optimizer/app.py
```

## Test

```bash
.venv/bin/python -m pytest openai_prompt_optimizer/tests
```

## Notes

- Agents are provider-independent.
- Provider selection uses a factory.
- The workflow retries failed validation up to two times.
- History uses Streamlit session state now and can be replaced with a database later.
