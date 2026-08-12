"""Core prompt optimization service orchestrator.

This module provides PromptService, orchestrating the multi-agent workflow including
category detection, optimization drafting, quality validation retries, reasoning generation,
and final response packaging.
"""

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
    """Orchestrator class for managing the agent workflow and execution lifecycle.

    Attributes:
        settings: AppSettings configuration object.
        provider_factory: Factory for creating LLM provider instances.
        analyzer_agent: Agent for prompt category classification.
        validation_agent: Agent for heuristic quality checking.
        response_agent: Agent for formatting final response payload.
        logger: Logger instance for tracking optimization lifecycle events.
    """

    def __init__(
        self,
        *,
        settings: AppSettings | None = None,
        provider_factory: ProviderFactory | None = None,
        analyzer_agent: PromptCategoryAnalyzerAgent | None = None,
        validation_agent: ValidationAgent | None = None,
        response_agent: ResponseAgent | None = None,
    ) -> None:
        """Initialize PromptService with configuration and agent components.

        Args:
            settings: Optional AppSettings instance.
            provider_factory: Optional ProviderFactory instance.
            analyzer_agent: Optional PromptCategoryAnalyzerAgent instance.
            validation_agent: Optional ValidationAgent instance.
            response_agent: Optional ResponseAgent instance.
        """
        self.settings = settings or get_settings()
        self.provider_factory = provider_factory or ProviderFactory(self.settings)
        self.analyzer_agent = analyzer_agent or PromptCategoryAnalyzerAgent()
        self.validation_agent = validation_agent or ValidationAgent()
        self.response_agent = response_agent or ResponseAgent()
        self.logger = get_logger(__name__)

    def optimize(self, *, prompt: str, provider_choice: ProviderChoice) -> FinalResponse:
        """Execute complete multi-agent prompt optimization workflow.

        Steps:
        1. Validate input prompt non-emptiness.
        2. Instantiate requested or auto-selected LLM provider.
        3. Detect prompt category via AnalyzerAgent.
        4. Initialize PromptRunContext with title inference.
        5. Execute optimization drafting with ValidationAgent retry loop.
        6. Generate explanation reasoning via ReasoningAgent.
        7. Package final response via ResponseAgent.

        Args:
            prompt: User raw prompt input string.
            provider_choice: Chosen provider option ('Auto Select Best Model', 'OpenAI', etc.).

        Returns:
            FinalResponse: Complete optimization result payload.

        Raises:
            ValueError: If prompt is empty or whitespace-only.
            ProviderError: If LLM optimization fails or fails to produce a result.
        """
        # Step 1: Input validation check
        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        # Step 2: Instantiate LLM provider using factory
        provider = self.provider_factory.create(provider_choice)

        # Step 3: Run Category Analyzer Agent
        category_result = self.analyzer_agent.run(prompt)

        # Step 4: Build initial execution context
        context = PromptRunContext(
            original_prompt=prompt,
            category=category_result.category,
            title=infer_title(prompt),
            work=prompt,
        )

        # Instantiate Optimization Agent with active provider
        optimizer_agent = PromptOptimizationAgent(provider)
        validation = None
        draft = None

        # Step 5: Optimization & Validation Retry Loop (up to max_validation_retries + 1 attempts)
        for attempt in range(self.settings.max_validation_retries + 1):
            self.logger.info("Optimization attempt %s for category %s", attempt + 1, context.category)
            
            # Generate optimized draft prompt
            draft = optimizer_agent.run(context)
            
            # Validate draft using Validation Agent heuristics
            validation = self.validation_agent.run(draft.optimized_prompt)
            
            # Break loop early if prompt passes validation checks
            if validation.status == "VALID":
                break
                
            # Attach feedback instructions to context for next retry attempt
            context.feedback = validation.feedback

        # Ensure draft and validation outcomes exist
        if draft is None or validation is None:
            raise ProviderError("Optimization did not produce a result.")

        # Step 6: Generate concise non-technical improvement reasoning
        reasoning = ReasoningAgent(provider).run(
            original_prompt=prompt,
            optimized_prompt=draft.optimized_prompt,
        )

        # Step 7: Build and return normalized FinalResponse object
        return self.response_agent.run(
            category=context.category,
            optimized_prompt=draft.optimized_prompt,
            reasoning=reasoning,
            provider=provider.provider_name,
            model=provider.model_name,
            validation_status=validation.status,
        )
