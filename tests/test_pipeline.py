"""Tests run offline: FakeLLM replaces the real API call."""

import pytest

from agents import CategoryAgent, ReasoningAgent, ValidatorAgent
from llm import LLM, LLMError, parse_json
from pipeline import optimize

GOOD = (
    '{"optimized_prompt": "Role: Act as a senior marketing strategist.\\n'
    "Objective: Write a launch email for startup founders.\\n"
    "Context: The product is an AI notes app that saves founders time in meetings.\\n"
    "Instructions: Lead with the main benefit and end with one clear call to action.\\n"
    "Constraints: You must avoid jargon and keep it under 150 words.\\n"
    'Output Format: Subject line, preview text, then the email body."}'
)
WEAK = '{"optimized_prompt": "Write a nice email."}'


class FakeLLM(LLM):
    def __init__(self, drafts, reasoning='{"reasoning": "Clearer role and format."}'):
        self.provider, self.model = "Fake", "fake-model"
        self.drafts, self.reasoning = list(drafts), reasoning

    def ask(self, system, user):
        if '"reasoning"' in system:
            return self.reasoning
        return self.drafts.pop(0) if len(self.drafts) > 1 else self.drafts[0]


def test_happy_path():
    steps = []
    result = optimize("Write a launch email", llm=FakeLLM([GOOD]), on_step=steps.append)
    assert result.passed_validation and result.attempts == 1
    assert result.optimized_prompt.startswith("Role:")
    assert steps


def test_retries_with_feedback_until_valid():
    result = optimize("email", llm=FakeLLM([WEAK, GOOD]))
    assert result.passed_validation and result.attempts == 2


def test_gives_best_effort_after_max_attempts():
    result = optimize("email", llm=FakeLLM([WEAK]))
    assert not result.passed_validation and result.attempts == 3


def test_reasoning_falls_back_when_llm_returns_garbage():
    result = optimize("email", llm=FakeLLM([GOOD], reasoning="oops"))
    assert result.reasoning == ReasoningAgent.FALLBACK


def test_empty_prompt_rejected():
    with pytest.raises(ValueError):
        optimize("   ", llm=FakeLLM([GOOD]))


def test_parse_json_handles_fences_and_newlines():
    assert parse_json('```json\n{"a": "line1\nline2"}\n```') == {"a": "line1\nline2"}
    with pytest.raises(LLMError):
        parse_json("no json here")


def test_category_and_validator():
    assert CategoryAgent().run("Write Python code for an API") == "Coding"
    assert CategoryAgent().run("hello") == "General"
    assert ValidatorAgent().run("too short")
