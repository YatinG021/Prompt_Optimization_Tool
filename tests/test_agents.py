"""Unit tests for individual agent components (AnalyzerAgent and ValidationAgent)."""

from __future__ import annotations

from openai_prompt_optimizer.agents.analyzer_agent import PromptCategoryAnalyzerAgent
from openai_prompt_optimizer.agents.validation_agent import ValidationAgent


def test_analyzer_detects_coding_category() -> None:
    """Verify that PromptCategoryAnalyzerAgent correctly classifies coding prompt."""
    agent = PromptCategoryAnalyzerAgent()
    result = agent.run("Write Python code for a FastAPI endpoint.")
    assert result.category == "Coding"


def test_validation_requests_regeneration_for_short_prompt() -> None:
    """Verify that ValidationAgent flags short unstructured prompts for regeneration."""
    agent = ValidationAgent()
    result = agent.run("Write better.")
    assert result.status == "REGENERATE"
    assert result.issues


def test_validation_accepts_structured_prompt() -> None:
    """Verify that ValidationAgent accepts well-structured role-based prompts."""
    prompt = """
    Act as a senior content strategist.

    Task:
    Create a product launch email.

    Instructions:
    Focus on clarity, benefits, and a direct call to action.

    Requirements:
    The response should avoid jargon and must be concise.

    Output Format:
    Subject line, preview text, and email body.
    """
    agent = ValidationAgent()
    result = agent.run(prompt)
    assert result.status == "VALID"
