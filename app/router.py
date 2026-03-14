"""Intent classification, routing, and route logging."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.llm_client import LLMClient
from app.prompts import CLASSIFIER_SYSTEM_PROMPT, CLARIFYING_QUESTION, INTENTS, PERSONA_PROMPTS
from app.schemas import IntentResult

LOG_FILE = Path("route_log.jsonl")


def _safe_intent_payload(payload: Any) -> IntentResult:
    if not isinstance(payload, dict):
        return IntentResult(intent="unclear", confidence=0.0)

    intent = str(payload.get("intent", "unclear")).strip().lower()
    if intent not in INTENTS:
        intent = "unclear"

    try:
        confidence = float(payload.get("confidence", 0.0))
    except (TypeError, ValueError):
        confidence = 0.0

    confidence = max(0.0, min(1.0, confidence))
    return IntentResult(intent=intent, confidence=confidence)


def classify_intent(message: str, llm: LLMClient) -> dict[str, Any]:
    """Classify message intent using a lightweight LLM prompt and parse JSON safely."""
    raw = llm.chat(CLASSIFIER_SYSTEM_PROMPT, message, temperature=0.0)
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return {"intent": "unclear", "confidence": 0.0}

    result = _safe_intent_payload(payload)
    return {"intent": result.intent, "confidence": result.confidence}


def _manual_override(message: str) -> tuple[str | None, str]:
    stripped = message.strip()
    if not stripped.startswith("@"):
        return None, message

    head, _, tail = stripped.partition(" ")
    forced_intent = head[1:].strip().lower()
    if forced_intent in INTENTS:
        return forced_intent, tail.strip() or message
    return None, message


def _append_route_log(entry: dict[str, Any], log_path: Path | None = None) -> None:
    target_path = log_path or LOG_FILE
    target_path.parent.mkdir(parents=True, exist_ok=True)
    with target_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=True) + "\n")


def route_and_respond(
    message: str,
    intent_result: dict[str, Any],
    llm: LLMClient,
    confidence_threshold: float = 0.7,
) -> str:
    """Route request to a specialist persona and return final response."""
    intent = str(intent_result.get("intent", "unclear")).lower()
    try:
        confidence = float(intent_result.get("confidence", 0.0))
    except (TypeError, ValueError):
        confidence = 0.0

    if confidence < confidence_threshold:
        intent = "unclear"

    if intent == "unclear":
        return CLARIFYING_QUESTION

    system_prompt = PERSONA_PROMPTS.get(intent)
    if not system_prompt:
        return CLARIFYING_QUESTION

    return llm.chat(system_prompt, message, temperature=0.3)


def handle_message(
    message: str,
    llm: LLMClient,
    confidence_threshold: float = 0.7,
    log_path: Path | None = None,
) -> dict[str, Any]:
    """Orchestrate classification, optional override, routing, and logging."""
    forced_intent, routed_message = _manual_override(message)

    if forced_intent:
        intent_result = {"intent": forced_intent, "confidence": 1.0}
    else:
        intent_result = classify_intent(routed_message, llm)

    final_response = route_and_respond(
        routed_message, intent_result, llm, confidence_threshold=confidence_threshold
    )

    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "intent": intent_result.get("intent", "unclear"),
        "confidence": float(intent_result.get("confidence", 0.0)),
        "user_message": message,
        "final_response": final_response,
    }
    _append_route_log(log_entry, log_path=log_path)

    return {
        "intent": log_entry["intent"],
        "confidence": log_entry["confidence"],
        "final_response": final_response,
    }
