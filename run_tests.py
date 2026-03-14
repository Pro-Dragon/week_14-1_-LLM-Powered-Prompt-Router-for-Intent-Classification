"""Run sample routing tests and print intent/confidence/result summary."""

from __future__ import annotations

import os
from pathlib import Path

from app.llm_client import get_llm_client
from app.router import handle_message

TEST_MESSAGES = [
    "how do i sort a list of objects in python?",
    "explain this sql query for me",
    "This paragraph sounds awkward, can you help me fix it?",
    "I'm preparing for a job interview, any tips?",
    "what's the average of these numbers: 12, 45, 23, 67, 34",
    "Help me make this better.",
    "I need to write a function that takes a user id and returns their profile, but also i need help with my resume.",
    "hey",
    "Can you write me a poem about clouds?",
    "Rewrite this sentence to be more professional.",
    "I'm not sure what to do with my career.",
    "what is a pivot table",
    "fxi thsi bug pls: for i in range(10) print(i)",
    "How do I structure a cover letter?",
    "My boss says my writing is too verbose.",
    "invalid_json_test",
]


def main() -> None:
    os.environ.setdefault("LLM_PROVIDER", "fake")
    threshold = float(os.getenv("CONFIDENCE_THRESHOLD", "0.7"))
    llm = get_llm_client()

    # Start each test run from a clean log for deterministic evidence output.
    log_path = Path("route_log.jsonl")
    if log_path.exists():
        log_path.unlink()

    print("Running prompt-router test messages...\n")
    for idx, msg in enumerate(TEST_MESSAGES, start=1):
        result = handle_message(msg, llm, confidence_threshold=threshold)
        print(f"{idx:02d}. intent={result['intent']:<8} confidence={result['confidence']:.2f}")
        print(f"    user: {msg}")
        print(f"    resp: {result['final_response'][:120]}\n")

    print(f"Completed {len(TEST_MESSAGES)} tests. Log file: {log_path.resolve()}")


if __name__ == "__main__":
    main()
