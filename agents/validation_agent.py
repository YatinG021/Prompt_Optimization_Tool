"""Prompt validation agent implementation.

This module provides ValidationAgent, which assesses optimized prompt quality using
heuristic rules for length, structure, role definition, output formatting, and constraints.
"""

from __future__ import annotations

from openai_prompt_optimizer.schemas import ValidationResult


class ValidationAgent:
    """Agent responsible for checking whether an optimized prompt meets quality heuristics."""

    # Key structural and semantic signal phrases expected in high-quality prompts
    REQUIRED_SIGNALS = ("role", "objective", "task", "instructions", "output", "format")

    def run(self, optimized_prompt: str) -> ValidationResult:
        """Validate optimized prompt against quality heuristics.

        Args:
            optimized_prompt: Candidate optimized prompt text.

        Returns:
            ValidationResult: Model indicating 'VALID' or 'REGENERATE' status with feedback issues.
        """
        issues: list[str] = []
        normalized = optimized_prompt.lower()

        # Rule 1: Verify sufficient length (> 30 words)
        if len(optimized_prompt.split()) < 30:
            issues.append("The optimized prompt is too short and may still lack useful context.")
        
        # Rule 2: Verify readability structure (contains newline breaks)
        if "\n" not in optimized_prompt:
            issues.append("The optimized prompt is not structured into readable sections.")
        
        # Rule 3: Check for presence of AI role definition
        if not any(signal in normalized for signal in ("role", "act as", "you are")):
            issues.append("The prompt should define the AI role or perspective.")
        
        # Rule 4: Check for output format specification
        if not any(signal in normalized for signal in ("output", "format", "deliverable", "response")):
            issues.append("The prompt should specify the expected output format.")
        
        # Rule 5: Check for explicit requirements or constraints
        if not any(signal in normalized for signal in ("constraint", "avoid", "must", "should", "requirement")):
            issues.append("The prompt should include at least one useful requirement or constraint.")

        # If any quality check fails, return REGENERATE status with feedback
        if issues:
            return ValidationResult(
                status="REGENERATE",
                feedback=" ".join(issues),
                issues=issues,
            )
            
        # Return VALID status when all checks pass
        return ValidationResult(status="VALID")
