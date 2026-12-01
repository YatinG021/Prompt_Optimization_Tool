# ✨ Prompt Optimizer

A local Streamlit app that turns a rough prompt into a structured, high-quality prompt using a small pipeline of **4 agents**. Works with **OpenAI**, **Anthropic (Claude)** or **Google Gemini**.

## How it works

```mermaid
flowchart TD
    U([User types a prompt<br/>and picks a provider]) --> APP[app.py · Streamlit UI]
    APP --> LLM{llm.py<br/>Which provider?}
    LLM -- Auto --> AUTO[First provider with an API key<br/>OpenAI → Anthropic → Gemini]
    LLM -- chosen --> CAT
    AUTO --> CAT

    CAT[1 · CategoryAgent<br/>keyword match · no LLM call] --> OPT
    OPT[2 · OptimizerAgent<br/>LLM call: system + user prompt → JSON] --> VAL
    VAL{3 · ValidatorAgent<br/>role? objective? constraints?<br/>output format? long enough?}
    VAL -- issues found<br/>and tries left (max 3) --> FB[Send the issues back<br/>as feedback] --> OPT
    VAL -- passed or out of tries --> REA
    REA[4 · ReasoningAgent<br/>LLM call: why is it better?<br/>fallback text if it fails] --> RES

    RES[Result] --> UI[UI shows category · provider · validation<br/>optimized prompt · before/after · reasoning]
    UI --> EXP[Download TXT / JSON]
    UI --> HIS[Sidebar history · last 5 runs]
```

**LLM calls per run:** 2 to 4 (1–3 optimizer calls + 1 reasoning call). The category and validator agents are plain Python, so they're free and instant.

## Project structure

```text
openai_prompt_optimizer/
├── app.py         # Streamlit UI: input, results, history, downloads
├── pipeline.py    # Runs the agents in order, with the retry loop
├── agents.py      # CategoryAgent, OptimizerAgent, ValidatorAgent, ReasoningAgent
├── llm.py         # One LLM class for OpenAI / Anthropic / Gemini + JSON parsing
├── prompts.py     # System and user prompt templates
└── tests/         # Offline tests (fake LLM, no API calls)
```

## Key ideas

- **System prompt vs user prompt.** The system prompt sets the model's role and forces a JSON reply (`{"optimized_prompt": "..."}`). The user prompt carries the task: category, original prompt, and feedback from the previous try. See `prompts.py`.
- **Structured output.** Each provider is asked for JSON: OpenAI with `response_format`, Gemini with `response_mime_type`, Claude through the system prompt. `parse_json` also handles markdown code fences around the JSON.
- **Self-correcting loop.** If the validator finds problems (no role, no output format, …), they're sent back to the optimizer as feedback, up to 3 attempts.
- **Provider-agnostic agents.** Agents only call `llm.ask_json(system, user, key)`. Which API sits behind it is decided in `llm.py`.
- **Resilience.** 60s timeouts on every call; if a Gemini model is overloaded (503) or retired (404), the next model in the list is tried. The reasoning step never fails a run; it falls back to a default explanation.

## Run locally

```bash
cd openai_prompt_optimizer
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add at least one API key
streamlit run app.py
```

## Test

```bash
pytest
```

## License

MIT
