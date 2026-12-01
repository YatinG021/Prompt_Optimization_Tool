"""Classifies a prompt into a domain category via keyword scoring (no LLM call)."""

from __future__ import annotations

from openai_prompt_optimizer.schemas import CategoryResult


class PromptCategoryAnalyzerAgent:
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
        text = prompt.lower()
        scores = {cat: sum(k in text for k in kws) for cat, kws in self.CATEGORY_KEYWORDS.items()}
        best = max(scores, key=scores.get)  # first category wins ties
        return CategoryResult(category=best if scores[best] else "General Purpose")
