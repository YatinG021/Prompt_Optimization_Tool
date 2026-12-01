"""PromptService / provider tests using a fake provider (no network)."""

from __future__ import annotations

import pytest

from openai_prompt_optimizer.config.settings import AppSettings
from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider, ProviderError
from openai_prompt_optimizer.providers.provider_factory import ProviderFactory
from openai_prompt_optimizer.services.prompt_service import PromptService

GOOD = (
    '{"optimized_prompt": "Act as a senior marketing strategist.\\n\\n'
    'Task:\\nCreate a launch email for startup founders.\\n\\n'
    'Instructions:\\nFocus on benefits, clarity, and a direct call to action.\\n\\n'
    'Requirements:\\nThe response should avoid jargon and must be concise.\\n\\n'
    'Output Format:\\nSubject line, preview text, and email body."}'
)


class FakeProvider(BaseLLMProvider):
    provider_name = "Fake"
    model_name = "fake-model"

    def __init__(self, drafts: list[str] | None = None, reasoning: str | None = None) -> None:
        self.drafts = drafts or [GOOD]
        self.reasoning = reasoning or '{"reasoning": "Added a role, clear task, constraints and output format."}'

    def _complete(self, *, system_prompt: str, user_prompt: str) -> str:
        if "reasoning" in system_prompt.lower():
            return self.reasoning
        return self.drafts.pop(0) if len(self.drafts) > 1 else self.drafts[0]


class FakeFactory:
    def __init__(self, provider: FakeProvider) -> None:
        self.provider = provider

    def create(self, provider_choice):  # noqa: ANN001
        return self.provider


def make_service(provider: FakeProvider) -> PromptService:
    return PromptService(settings=AppSettings(max_validation_retries=2), provider_factory=FakeFactory(provider))


def test_prompt_service_runs_agent_workflow() -> None:
    steps: list[str] = []
    result = make_service(FakeProvider()).optimize(
        prompt="Write an email for our new AI notes app for startup founders.",
        provider_choice="Auto Select Best Model",
        on_step=steps.append,
    )
    assert result.category in {"Marketing", "Content Writing", "General Purpose"}
    assert "Act as" in result.optimized_prompt
    assert result.reasoning and result.provider == "Fake"
    assert result.validation_status == "VALID" and result.attempts == 1
    assert steps


def test_retries_until_valid() -> None:
    weak = '{"optimized_prompt": "Write an email."}'
    result = make_service(FakeProvider(drafts=[weak, GOOD])).optimize(prompt="email", provider_choice="OpenAI")
    assert result.validation_status == "VALID" and result.attempts == 2


def test_reasoning_falls_back_on_malformed_json() -> None:
    from openai_prompt_optimizer.agents.reasoning_agent import ReasoningAgent

    result = make_service(FakeProvider(reasoning="not json")).optimize(prompt="email", provider_choice="OpenAI")
    assert result.reasoning == ReasoningAgent.FALLBACK_REASONING


def test_empty_prompt_rejected() -> None:
    with pytest.raises(ValueError):
        make_service(FakeProvider()).optimize(prompt="   ", provider_choice="OpenAI")


def test_factory_auto_select_order_and_missing_keys() -> None:
    factory = ProviderFactory(AppSettings(anthropic_api_key="a", gemini_api_key="g"))
    assert factory.available() == ["Anthropic", "Gemini"]
    assert factory.create("Auto Select Best Model").provider_name == "Anthropic"
    with pytest.raises(ProviderError):
        ProviderFactory(AppSettings()).create("Auto Select Best Model")
