from __future__ import annotations

from openai_prompt_optimizer.schemas import ValidationResult


class ValidationAgent:
    REQUIRED_SIGNALS = ("role", "objective", "task", "instructions", "output", "format")

    def run(self, optimized_prompt: str) -> ValidationResult:
        issues: list[str] = []
        normalized = optimized_prompt.lower()

        if len(optimized_prompt.split()) < 30:
            issues.append("The optimized prompt is too short and may still lack useful context.")
        if "\n" not in optimized_prompt:
            issues.append("The optimized prompt is not structured into readable sections.")
        if not any(signal in normalized for signal in ("role", "act as", "you are")):
            issues.append("The prompt should define the AI role or perspective.")
        if not any(signal in normalized for signal in ("output", "format", "deliverable", "response")):
            issues.append("The prompt should specify the expected output format.")
        if not any(signal in normalized for signal in ("constraint", "avoid", "must", "should", "requirement")):
            issues.append("The prompt should include at least one useful requirement or constraint.")

        if issues:
            return ValidationResult(
                status="REGENERATE",
                feedback=" ".join(issues),
                issues=issues,
            )
        return ValidationResult(status="VALID")
