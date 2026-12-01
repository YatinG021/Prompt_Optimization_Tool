"""The four agents of the pipeline.

  CategoryAgent   - plain Python (keyword matching), no LLM call
  OptimizerAgent  - LLM call: rewrites the prompt
  ValidatorAgent  - plain Python (rule checks), no LLM call
  ReasoningAgent  - LLM call: explains what improved
"""

from __future__ import annotations

from llm import LLM, LLMError
from prompts import (
    OPTIMIZER_SYSTEM_PROMPT,
    OPTIMIZER_USER_PROMPT,
    REASONING_SYSTEM_PROMPT,
    REASONING_USER_PROMPT,
)


class CategoryAgent:
    KEYWORDS = {
        "Coding": ["code", "function", "python", "javascript", "api", "build", "implement"],
        "Debugging": ["debug", "bug", "error", "fix", "traceback", "exception", "crash"],
        "Research": ["research", "sources", "study", "paper", "compare", "evidence"],
        "Marketing": ["marketing", "campaign", "brand", "audience", "launch", "conversion"],
        "Resume Building": ["resume", "cv", "linkedin", "job", "career", "interview"],
        "Content Writing": ["blog", "article", "content", "write", "newsletter", "email"],
        "Education": ["teach", "explain", "lesson", "exam", "quiz", "student"],
        "Business": ["business", "strategy", "sales", "product", "roadmap", "market"],
        "Data Analysis": ["data", "sql", "dashboard", "chart", "analytics", "dataset"],
        "Brainstorming": ["brainstorm", "ideas", "creative", "concepts", "names", "suggest"],
    }

    def run(self, prompt: str) -> str:
        text = prompt.lower()
        scores = {cat: sum(word in text for word in words) for cat, words in self.KEYWORDS.items()}
        best = max(scores, key=scores.get)
        return best if scores[best] > 0 else "General"


class OptimizerAgent:
    def __init__(self, llm: LLM) -> None:
        self.llm = llm

    def run(self, prompt: str, category: str, feedback: str = "None") -> str:
        user_prompt = OPTIMIZER_USER_PROMPT.format(category=category, prompt=prompt, feedback=feedback)
        return self.llm.ask_json(OPTIMIZER_SYSTEM_PROMPT, user_prompt, key="optimized_prompt")


class ValidatorAgent:
    # Each rule: (words that should appear, message if none of them do)
    RULES = [
        (["role", "act as", "you are"], "Define the AI's role."),
        (["objective", "goal", "task"], "State the main objective."),
        (["constraint", "avoid", "must", "should"], "Add at least one constraint."),
        (["output", "format"], "Specify the output format."),
    ]

    def run(self, optimized_prompt: str) -> list[str]:
        """Return a list of problems. An empty list means the prompt passed."""
        text = optimized_prompt.lower()
        issues = [message for words, message in self.RULES if not any(w in text for w in words)]
        if len(optimized_prompt.split()) < 30:
            issues.append("Too short - add more context.")
        return issues


class ReasoningAgent:
    FALLBACK = (
        "The prompt now gives the AI a clear role, a specific goal, useful context, firm constraints "
        "and an exact output format, so the answer is more focused, consistent and useful."
    )

    def __init__(self, llm: LLM) -> None:
        self.llm = llm

    def run(self, original: str, optimized: str) -> str:
        user_prompt = REASONING_USER_PROMPT.format(original=original, optimized=optimized)
        try:
            return self.llm.ask_json(REASONING_SYSTEM_PROMPT, user_prompt, key="reasoning")
        except LLMError:
            return self.FALLBACK  # the explanation is nice-to-have, never fail the run for it
