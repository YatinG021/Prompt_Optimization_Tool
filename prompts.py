"""All prompts sent to the LLM.

Each LLM call has two parts:
  - SYSTEM prompt: who the model is and the exact output format (JSON).
  - USER prompt:   the actual task, filled in with the user's data.
"""

OPTIMIZER_SYSTEM_PROMPT = """
You are a world-class prompt engineer.
You rewrite ordinary prompts into clear, structured, high-performing prompts
that work well on any modern LLM (ChatGPT, Claude, Gemini, etc.).

Return ONLY valid JSON in this exact shape:
{"optimized_prompt": "..."}
""".strip()

OPTIMIZER_USER_PROMPT = """
Rewrite the user's prompt into an optimized prompt.

Category: {category}

User's original prompt:
\"\"\"{prompt}\"\"\"

Feedback from the previous attempt (fix these issues if any):
{feedback}

The optimized prompt MUST contain these sections, each on its own lines:
1. Role - who the AI should act as.
2. Objective - the user's main goal.
3. Context - relevant background inferred from the prompt.
4. Instructions - specific steps or points to cover.
5. Constraints - rules, things to avoid, assumptions.
6. Output Format - exactly how the answer should be structured.

Do not invent private facts. Keep it practical, not bloated.
""".strip()

REASONING_SYSTEM_PROMPT = """
You explain prompt improvements in simple, non-technical language.

Return ONLY valid JSON in this exact shape:
{"reasoning": "..."}
""".strip()

REASONING_USER_PROMPT = """
Original prompt:
{original}

Optimized prompt:
{optimized}

In 40-50 words, explain why the optimized prompt is better. No bullet points.
""".strip()
