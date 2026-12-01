"""One small wrapper around three LLM APIs (OpenAI, Anthropic, Gemini).

The rest of the app only calls `LLM(choice).ask_json(system, user, key)`
and never needs to know which provider is behind it.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

PROVIDERS = ["OpenAI", "Anthropic", "Gemini"]
API_KEYS = {
    "OpenAI": os.getenv("OPENAI_API_KEY"),
    "Anthropic": os.getenv("ANTHROPIC_API_KEY"),
    "Gemini": os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"),
}
MODELS = {
    "OpenAI": os.getenv("OPENAI_MODEL", "gpt-4o"),
    "Anthropic": os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"),
    "Gemini": os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest"),
}
# If the chosen Gemini model is overloaded (503) or retired (404), try these next.
# "-latest" aliases always point to Google's current model, so they don't get retired.
GEMINI_FALLBACKS = ["gemini-flash-lite-latest", "gemini-flash-latest"]
TIMEOUT_SECONDS = 60


class LLMError(RuntimeError):
    """Any problem talking to the LLM: missing key, API error, or bad JSON."""


def available_providers() -> list[str]:
    return [p for p in PROVIDERS if API_KEYS[p]]


def parse_json(text: str) -> dict:
    """Read a JSON object from the reply, even if it is wrapped in ```json fences or extra text."""
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        raise LLMError("The model did not return JSON.")
    try:
        return json.loads(match.group(0), strict=False)  # strict=False allows raw newlines in strings
    except json.JSONDecodeError as exc:
        raise LLMError(f"The model returned invalid JSON: {exc}") from exc


class LLM:
    def __init__(self, choice: str = "Auto") -> None:
        if choice == "Auto":
            if not available_providers():
                raise LLMError("No API key found. Add OPENAI_API_KEY, ANTHROPIC_API_KEY or GEMINI_API_KEY to .env")
            choice = available_providers()[0]
        if not API_KEYS.get(choice):
            raise LLMError(f"No API key configured for {choice}.")
        self.provider = choice
        self.model = MODELS[choice]

    def ask_json(self, system: str, user: str, key: str) -> str:
        """Send system + user prompt, parse the JSON reply, and return the value at `key`."""
        value = parse_json(self.ask(system, user)).get(key)
        if not isinstance(value, str) or not value.strip():
            raise LLMError(f"The model's JSON had no '{key}' field.")
        return value.strip()

    def ask(self, system: str, user: str) -> str:
        """Send one request to the selected provider and return the raw text reply."""
        try:
            if self.provider == "OpenAI":
                return self._openai(system, user)
            if self.provider == "Anthropic":
                return self._anthropic(system, user)
            return self._gemini(system, user)
        except LLMError:
            raise
        except Exception as exc:
            raise LLMError(f"{self.provider} request failed: {exc}") from exc

    def _openai(self, system: str, user: str) -> str:
        from openai import OpenAI

        client = OpenAI(api_key=API_KEYS["OpenAI"], timeout=TIMEOUT_SECONDS)
        response = client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            response_format={"type": "json_object"},  # forces a JSON reply
        )
        return response.choices[0].message.content or ""

    def _anthropic(self, system: str, user: str) -> str:
        from anthropic import Anthropic

        client = Anthropic(api_key=API_KEYS["Anthropic"], timeout=TIMEOUT_SECONDS)
        response = client.messages.create(
            model=self.model,
            max_tokens=2000,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return "".join(block.text for block in response.content if block.type == "text")

    def _gemini(self, system: str, user: str) -> str:
        from google import genai
        from google.genai import types

        client = genai.Client(
            api_key=API_KEYS["Gemini"], http_options=types.HttpOptions(timeout=TIMEOUT_SECONDS * 1000)
        )
        config = types.GenerateContentConfig(
            system_instruction=system,
            response_mime_type="application/json",  # forces a JSON reply
        )
        errors = []
        for model in dict.fromkeys([self.model, *GEMINI_FALLBACKS]):  # ordered, no duplicates
            try:
                text = client.models.generate_content(model=model, contents=user, config=config).text
                if text:
                    self.model = model  # remember which model actually answered
                    return text
            except Exception as exc:
                errors.append(f"{model}: {str(exc)[:120]}")
        raise LLMError("Gemini failed on every model. " + " | ".join(errors))
