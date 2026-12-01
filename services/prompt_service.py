"""Orchestrates the agent pipeline: analyze → optimize ⇄ validate → explain → respond."""

from __future__ import annotations

import logging
from typing import Callable

from openai_prompt_optimizer.agents.analyzer_agent import PromptCategoryAnalyzerAgent
from openai_prompt_optimizer.agents.optimizer_agent import PromptOptimizationAgent
from openai_prompt_optimizer.agents.reasoning_agent import ReasoningAgent
from openai_prompt_optimizer.agents.response_agent import ResponseAgent
from openai_prompt_optimizer.agents.validation_agent import ValidationAgent
from openai_prompt_optimizer.config.settings import AppSettings, ProviderChoice, get_settings
from openai_prompt_optimizer.providers.provider_factory import ProviderFactory
from openai_prompt_optimizer.schemas import FinalResponse, PromptRunContext
from openai_prompt_optimizer.utils.helpers import infer_title

logger = logging.getLogger(__name__)


class PromptService:
    def __init__(
        self,
        *,
        settings: AppSettings | None = None,
        provider_factory: ProviderFactory | None = None,
        analyzer_agent: PromptCategoryAnalyzerAgent | None = None,
        validation_agent: ValidationAgent | None = None,
        response_agent: ResponseAgent | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.provider_factory = provider_factory or ProviderFactory(self.settings)
        self.analyzer_agent = analyzer_agent or PromptCategoryAnalyzerAgent()
        self.validation_agent = validation_agent or ValidationAgent()
        self.response_agent = response_agent or ResponseAgent()

    def optimize(
        self, *, prompt: str, provider_choice: ProviderChoice, on_step: Callable[[str], None] | None = None
    ) -> FinalResponse:
        """Run the full pipeline. `on_step` (optional) receives a short label as each stage starts."""
        step = on_step or (lambda _: None)
        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        provider = self.provider_factory.create(provider_choice)
        step(f"Analyzer: detecting category (provider: {provider.provider_name})")
        category = self.analyzer_agent.run(prompt).category
        context = PromptRunContext(
            original_prompt=prompt, category=category, title=infer_title(prompt), work=prompt
        )
        optimizer = PromptOptimizationAgent(provider)

        # Draft, validate, and retry with feedback up to max_validation_retries times.
        for attempt in range(1, self.settings.max_validation_retries + 2):
            logger.info("Optimization attempt %s (%s)", attempt, category)
            step(f"Optimizer: drafting prompt (attempt {attempt})")
            draft = optimizer.run(context)
            step("Validator: checking role, structure, constraints, output format")
            validation = self.validation_agent.run(draft.optimized_prompt)
            if validation.status == "VALID":
                break
            context.feedback = validation.feedback

        step("Reasoner: explaining the improvements")
        reasoning = ReasoningAgent(provider).run(original_prompt=prompt, optimized_prompt=draft.optimized_prompt)
        return self.response_agent.run(
            category=category,
            optimized_prompt=draft.optimized_prompt,
            reasoning=reasoning,
            provider=provider.provider_name,
            model=provider.model_name,
            validation_status=validation.status,
            attempts=attempt,
        )
