from __future__ import annotations

import json
from pathlib import Path

from app.llm_client import FakeLLMClient
from app.prompts import CLASSIFIER_SYSTEM_PROMPT, CLARIFYING_QUESTION, PERSONA_PROMPTS
from app.router import classify_intent, handle_message, route_and_respond


class BrokenClassifierLLM:
    def chat(self, system_prompt: str, user_message: str, temperature: float = 0.0) -> str:
        _ = system_prompt, user_message, temperature
        return "{this-is-invalid-json"


class SpyLLM:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, float]] = []

    def chat(self, system_prompt: str, user_message: str, temperature: float = 0.2) -> str:
        self.calls.append((system_prompt, user_message, temperature))
        if "intent classifier" in system_prompt.lower():
            return json.dumps({"intent": "data", "confidence": 0.91})
        return "specialist-response"


def test_core_prompts_exist_and_are_distinct() -> None:
    required = {"code", "data", "writing", "career"}
    assert required.issubset(PERSONA_PROMPTS.keys())
    assert len(PERSONA_PROMPTS) >= 4
    assert len(set(PERSONA_PROMPTS.values())) == len(PERSONA_PROMPTS)


def test_classifier_returns_expected_schema() -> None:
    llm = FakeLLMClient()
    result = classify_intent("how to fix python bug", llm)
    assert set(result.keys()) == {"intent", "confidence"}
    assert isinstance(result["intent"], str)
    assert isinstance(result["confidence"], float)


def test_classifier_handles_malformed_json_gracefully() -> None:
    result = classify_intent("anything", BrokenClassifierLLM())
    assert result == {"intent": "unclear", "confidence": 0.0}


def test_route_and_respond_routes_using_specialist_prompt() -> None:
    llm = SpyLLM()
    intent_result = {"intent": "data", "confidence": 0.95}
    final = route_and_respond("what is median", intent_result, llm)
    assert final == "specialist-response"
    assert llm.calls[0][0] == PERSONA_PROMPTS["data"]


def test_unclear_intent_returns_clarifying_question() -> None:
    llm = FakeLLMClient()
    result = route_and_respond("help", {"intent": "unclear", "confidence": 0.9}, llm)
    assert result.endswith("career advice?")
    assert result == CLARIFYING_QUESTION


def test_logging_writes_required_jsonl_fields(tmp_path: Path) -> None:
    llm = FakeLLMClient()
    log_path = tmp_path / "route_log.jsonl"

    result = handle_message("what is a pivot table", llm, confidence_threshold=0.7, log_path=log_path)
    assert "final_response" in result

    lines = log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1

    entry = json.loads(lines[0])
    assert {"intent", "confidence", "user_message", "final_response"}.issubset(entry.keys())


def test_classifier_prompt_is_strict_json_instruction() -> None:
    prompt = CLASSIFIER_SYSTEM_PROMPT.lower()
    assert "json" in prompt
    assert "intent" in prompt
    assert "confidence" in prompt
