from __future__ import annotations

from openai_prompt_optimizer.config.settings import AppSettings
from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider
from openai_prompt_optimizer.services.prompt_service import PromptService


class FakeProvider(BaseLLMProvider):
    provider_name = "Fake"
    model_name = "fake-model"

    def _complete(self, *, system_prompt: str, user_prompt: str) -> str:
        if "reasoning" in system_prompt.lower():
            return (
                '{"reasoning": "The prompt was improved by adding a clear role, focused task, '
                'structured instructions, constraints, and output format so the AI can produce a useful answer."}'
            )
        return (
            '{"optimized_prompt": "Act as a senior marketing strategist.\\n\\n'
            'Task:\\nCreate a launch email for startup founders.\\n\\n'
            'Instructions:\\nFocus on benefits, clarity, and a direct call to action.\\n\\n'
            'Requirements:\\nThe response should avoid jargon and must be concise.\\n\\n'
            'Output Format:\\nSubject line, preview text, and email body."}'
        )


class FakeProviderFactory:
    def create(self, provider_choice):  # noqa: ANN001
        return FakeProvider()


def test_prompt_service_runs_agent_workflow() -> None:
    service = PromptService(
        settings=AppSettings(max_validation_retries=2),
        provider_factory=FakeProviderFactory(),  # type: ignore[arg-type]
    )
    result = service.optimize(
        prompt="Write an email for our new AI notes app for startup founders.",
        provider_choice="Auto Select Best Model",
    )

    assert result.category in {"Marketing", "Content Writing", "General Purpose"}
    assert "Act as" in result.optimized_prompt
    assert result.reasoning
    assert result.provider == "Fake"
