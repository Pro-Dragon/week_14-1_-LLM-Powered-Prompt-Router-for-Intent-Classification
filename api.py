"""FastAPI interface for evaluator-friendly prompt router testing."""

from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.llm_client import get_llm_client
from app.router import handle_message

app = FastAPI(title="LLM Prompt Router", version="1.0.0")


class RouteRequest(BaseModel):
    message: str = Field(min_length=1, description="User message to route")
    threshold: float = Field(default=0.7, ge=0.0, le=1.0)


class RouteResponse(BaseModel):
    intent: str
    confidence: float
    final_response: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/route", response_model=RouteResponse)
def route(payload: RouteRequest) -> RouteResponse:
    llm = get_llm_client()
    result = handle_message(payload.message, llm, confidence_threshold=payload.threshold)
    return RouteResponse(**result)
