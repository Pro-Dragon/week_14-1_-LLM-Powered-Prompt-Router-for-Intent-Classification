"""LLM client abstraction with OpenAI and offline fake provider support."""

from __future__ import annotations

import json
import os
from typing import Protocol

from dotenv import load_dotenv

load_dotenv()


class LLMClient(Protocol):
    def chat(self, system_prompt: str, user_message: str, temperature: float = 0.2) -> str:
        """Send a chat request and return model text output."""


class OpenAIClient:
    """OpenAI Responses API-backed client."""

    def __init__(self) -> None:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError(
                "openai package is not installed. Run: pip install -r requirements.txt"
            ) from exc

        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")

        self._model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        self._client = OpenAI(api_key=api_key)

    def chat(self, system_prompt: str, user_message: str, temperature: float = 0.2) -> str:
        response = self._client.responses.create(
            model=self._model,
            temperature=temperature,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        )
        return response.output_text.strip()


class FakeLLMClient:
    """Deterministic local stub used for tests and environments without API keys."""

    def chat(self, system_prompt: str, user_message: str, temperature: float = 0.2) -> str:
        text = user_message.lower().strip()
        _ = temperature

        if "intent classifier" in system_prompt.lower():
            intent = "unclear"
            confidence = 0.55

            if any(word in text for word in ["python", "sql", "bug", "function", "code"]):
                intent = "code"
                confidence = 0.9
            elif any(word in text for word in ["average", "dataset", "pivot", "data", "correlation"]):
                intent = "data"
                confidence = 0.88
            elif any(word in text for word in ["paragraph", "rewrite", "writing", "verbose", "sentence"]):
                intent = "writing"
                confidence = 0.9
            elif any(word in text for word in ["career", "resume", "interview", "cover letter", "job"]):
                intent = "career"
                confidence = 0.86

            if "invalid_json_test" in text:
                return "not json"

            return json.dumps({"intent": intent, "confidence": confidence})

        return (
            f"[{system_prompt.split('.', 1)[0]}] "
            f"Response for: {user_message[:180]}"
        )


def get_llm_client() -> LLMClient:
    provider = os.getenv("LLM_PROVIDER", "fake").strip().lower()
    if provider == "openai":
        return OpenAIClient()
    return FakeLLMClient()
