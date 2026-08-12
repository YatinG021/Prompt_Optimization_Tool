"""System and user prompt templates for Prompt Optimization and Reasoning agents.

This module stores raw prompt template constants formatted by BaseLLMProvider when
submitting completion requests to LLM APIs.
"""

from __future__ import annotations


# System instruction given to LLM for prompt optimization requests
OPTIMIZER_SYSTEM_PROMPT = """
You are a world-class prompt optimization agent.
Your job is to transform ordinary user prompts into clear, structured,
high-performing prompts that work well across modern LLMs.

Return only valid JSON with this exact shape:
{"optimized_prompt": "..."}
""".strip()


# User prompt template containing contextual details and framework guidelines
BASE_OPTIMIZATION_PROMPT = """
Optimize the user's prompt using this universal prompt-engineering framework.

Detected category:
{CATEGORY}

Inferred title:
{TITLE}

User's original work/request:
{WORK}

Validation feedback from previous attempt:
{FEEDBACK}

Improve the prompt for:
- Clarity
- Context
- Specificity
- Structure
- Instructions
- Output formatting
- Useful constraints

The optimized prompt should include:
1. A clear role or perspective for the AI.
2. The user's main objective.
3. Relevant context inferred from the prompt.
4. Specific instructions.
5. Constraints or assumptions when helpful.
6. A clean output format.

Do not invent private facts.
Do not add unnecessary complexity.
Make the final optimized prompt ready to paste into ChatGPT, Claude, Gemini, DeepSeek, or another LLM.
""".strip()


# System instruction given to LLM for generating prompt improvement explanation
REASONING_SYSTEM_PROMPT = """
You are a concise explanation agent.
Explain prompt improvements in simple non-technical language.

Return only valid JSON with this exact shape:
{"reasoning": "..."}
""".strip()


# User prompt template for asking LLM to explain why the prompt was improved
REASONING_USER_PROMPT = """
Original prompt:
{ORIGINAL_PROMPT}

Optimized prompt:
{OPTIMIZED_PROMPT}

Write one concise explanation of the improvements.
Rules:
- 40 to 50 words maximum.
- Easy to understand.
- Non-technical.
- No bullet points.
""".strip()
