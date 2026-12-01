"""Heuristic quality gate: returns VALID, or REGENERATE with feedback for the next attempt."""

from __future__ import annotations

from openai_prompt_optimizer.schemas import ValidationResult


class ValidationAgent:
    # (signals — any one must appear, issue reported if none do)
    RULES: tuple[tuple[tuple[str, ...], str], ...] = (
        (("role", "act as", "you are"), "The prompt should define the AI role or perspective."),
        (("output", "format", "deliverable", "response"), "The prompt should specify the expected output format."),
        (("constraint", "avoid", "must", "should", "requirement"),
         "The prompt should include at least one useful requirement or constraint."),
    )

    def run(self, optimized_prompt: str) -> ValidationResult:
        text = optimized_prompt.lower()
        issues: list[str] = []
        if len(optimized_prompt.split()) < 30:
            issues.append("The optimized prompt is too short and may still lack useful context.")
        if "\n" not in optimized_prompt:
            issues.append("The optimized prompt is not structured into readable sections.")
        issues += [msg for signals, msg in self.RULES if not any(s in text for s in signals)]

        if issues:
            return ValidationResult(status="REGENERATE", feedback=" ".join(issues), issues=issues)
        return ValidationResult(status="VALID")
