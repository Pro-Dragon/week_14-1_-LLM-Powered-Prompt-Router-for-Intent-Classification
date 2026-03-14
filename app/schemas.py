"""Shared schemas for classifier and routing outputs."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class IntentResult:
    intent: str
    confidence: float
