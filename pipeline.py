"""Runs the agents in order:

  Category -> Optimizer -> Validator --(issues? retry with feedback, max 3 tries)--> Reasoning
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from agents import CategoryAgent, OptimizerAgent, ReasoningAgent, ValidatorAgent
from llm import LLM

MAX_ATTEMPTS = 3


@dataclass
class Result:
    category: str
    optimized_prompt: str
    reasoning: str
    provider: str
    model: str
    passed_validation: bool
    attempts: int


def optimize(
    prompt: str,
    provider: str = "Auto",
    on_step: Callable[[str], None] = lambda msg: None,
    llm: LLM | None = None,
) -> Result:
    if not prompt.strip():
        raise ValueError("Prompt cannot be empty.")
    llm = llm or LLM(provider)

    on_step(f"Category agent: classifying prompt (using {llm.provider})")
    category = CategoryAgent().run(prompt)

    optimizer, validator = OptimizerAgent(llm), ValidatorAgent()
    feedback = "None"
    for attempt in range(1, MAX_ATTEMPTS + 1):
        on_step(f"Optimizer agent: rewriting prompt (attempt {attempt})")
        optimized = optimizer.run(prompt, category, feedback)

        on_step("Validator agent: checking role, objective, constraints, output format")
        issues = validator.run(optimized)
        if not issues:
            break
        feedback = "\n".join(f"- {issue}" for issue in issues)

    on_step("Reasoning agent: explaining the improvements")
    reasoning = ReasoningAgent(llm).run(prompt, optimized)

    return Result(category, optimized, reasoning, llm.provider, llm.model, not issues, attempt)
