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
        normalized = prompt.lower()
        best_category = "General Purpose"
        best_score = 0

        for category, keywords in self.CATEGORY_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in normalized)
            if score > best_score:
                best_category = category
                best_score = score

        return CategoryResult(category=best_category)
