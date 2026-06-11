from __future__ import annotations

from openai_prompt_optimizer.agents.analyzer_agent import PromptCategoryAnalyzerAgent
from openai_prompt_optimizer.agents.optimizer_agent import PromptOptimizationAgent
from openai_prompt_optimizer.agents.reasoning_agent import ReasoningAgent
from openai_prompt_optimizer.agents.response_agent import ResponseAgent
from openai_prompt_optimizer.agents.validation_agent import ValidationAgent
from openai_prompt_optimizer.config.settings import AppSettings, ProviderChoice, get_settings
from openai_prompt_optimizer.providers.base_provider import ProviderError
from openai_prompt_optimizer.providers.provider_factory import ProviderFactory
from openai_prompt_optimizer.schemas import FinalResponse, PromptRunContext
from openai_prompt_optimizer.utils.helpers import infer_title
from openai_prompt_optimizer.utils.logger import get_logger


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
        self.logger = get_logger(__name__)

    def optimize(self, *, prompt: str, provider_choice: ProviderChoice) -> FinalResponse:
        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        provider = self.provider_factory.create(provider_choice)
        category_result = self.analyzer_agent.run(prompt)
        context = PromptRunContext(
            original_prompt=prompt,
            category=category_result.category,
            title=infer_title(prompt),
            work=prompt,
        )

        optimizer_agent = PromptOptimizationAgent(provider)
        validation = None
        draft = None

        for attempt in range(self.settings.max_validation_retries + 1):
            self.logger.info("Optimization attempt %s for category %s", attempt + 1, context.category)
            draft = optimizer_agent.run(context)
            validation = self.validation_agent.run(draft.optimized_prompt)
            if validation.status == "VALID":
                break
            context.feedback = validation.feedback

        if draft is None or validation is None:
            raise ProviderError("Optimization did not produce a result.")

        reasoning = ReasoningAgent(provider).run(
            original_prompt=prompt,
            optimized_prompt=draft.optimized_prompt,
        )
        return self.response_agent.run(
            category=context.category,
            optimized_prompt=draft.optimized_prompt,
            reasoning=reasoning,
            provider=provider.provider_name,
            model=provider.model_name,
            validation_status=validation.status,
        )
