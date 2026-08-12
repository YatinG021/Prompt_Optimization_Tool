"""Unit tests for PromptService workflow orchestrator.

Tests end-to-end multi-agent prompt optimization execution using a fake LLM provider.
"""

from __future__ import annotations

from openai_prompt_optimizer.config.settings import AppSettings
from openai_prompt_optimizer.providers.base_provider import BaseLLMProvider
from openai_prompt_optimizer.services.prompt_service import PromptService


class FakeProvider(BaseLLMProvider):
    """Mock LLM provider adapter for testing prompt service execution without external API calls."""

    provider_name = "Fake"
    model_name = "fake-model"

    def _complete(self, *, system_prompt: str, user_prompt: str) -> str:
        """Return pre-canned JSON responses based on system prompt intent."""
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
    """Mock ProviderFactory returning FakeProvider instance."""

    def create(self, provider_choice):  # noqa: ANN001
        """Create and return mock FakeProvider instance."""
        return FakeProvider()


def test_prompt_service_runs_agent_workflow() -> None:
    """Verify that PromptService successfully completes agent workflow and produces valid response."""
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
