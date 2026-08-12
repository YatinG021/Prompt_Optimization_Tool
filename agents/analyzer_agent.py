"""Prompt category analyzer agent implementation.

This module provides PromptCategoryAnalyzerAgent, which scans raw user prompts using
keyword matching heuristics to classify prompts into functional domain categories.
"""

from __future__ import annotations

from openai_prompt_optimizer.schemas import CategoryResult


class PromptCategoryAnalyzerAgent:
    """Agent responsible for classifying user prompts into functional domain categories.

    Uses keyword dictionary heuristics to score and select the best matching category.
    """

    # Keyword mapping dictionary for domain categorization scoring
    CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
        "Coding": ("code", "function", "python", "javascript", "api", "build", "implement"),
        "Debugging": ("debug", "bug", "error", "fix", "traceback", "exception", "crash"),
        "Research": ("research", "sources", "study", "paper", "compare", "evidence"),
        "Marketing": ("marketing", "campaign", "brand", "audience", "copy", "conversion"),
        "Resume Building": ("resume", "cv", "linkedin", "job", "career", "interview"),
        "Content Writing": ("blog", "article", "content", "write", "newsletter", "post"),
        "Education": ("teach", "explain", "lesson", "exam", "quiz", "student"),
        "Business": ("business", "strategy", "sales", "product", "roadmap", "market"),
        "Data Analysis": ("data", "sql", "dashboard", "chart", "analytics", "dataset"),
        "Product Design": ("ux", "ui", "design", "prototype", "wireframe", "user flow"),
        "Brainstorming": ("brainstorm", "ideas", "creative", "concepts", "names", "suggest"),
    }

    def run(self, prompt: str) -> CategoryResult:
        """Analyze prompt text and determine the highest-scoring category.

        Args:
            prompt: User raw prompt text.

        Returns:
            CategoryResult: Pydantic model containing detected category string.
        """
        # Convert prompt to lowercase for case-insensitive matching
        normalized = prompt.lower()
        best_category = "General Purpose"
        best_score = 0

        # Score prompt against keyword sets for each domain category
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in normalized)
            # Update best matching category if current score is strictly higher
            if score > best_score:
                best_category = category
                best_score = score

        return CategoryResult(category=best_category)
