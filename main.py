"""CLI entrypoint for the LLM prompt router service."""

from __future__ import annotations

import argparse

from app.llm_client import get_llm_client
from app.router import handle_message


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LLM prompt router service")
    parser.add_argument("message", nargs="?", help="User message to route")
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.7,
        help="Confidence threshold below which intent becomes unclear",
    )
    return parser


def run_interactive(threshold: float) -> None:
    llm = get_llm_client()
    print("Prompt Router CLI (type 'exit' to quit)")
    while True:
        message = input("\nYou> ").strip()
        if message.lower() in {"exit", "quit"}:
            break

        result = handle_message(message, llm, confidence_threshold=threshold)
        print(f"Intent: {result['intent']} | Confidence: {result['confidence']:.2f}")
        print(f"Assistant> {result['final_response']}")


def main() -> None:
    args = build_parser().parse_args()
    llm = get_llm_client()

    if args.message:
        result = handle_message(args.message, llm, confidence_threshold=args.threshold)
        print(f"Intent: {result['intent']} | Confidence: {result['confidence']:.2f}")
        print(result["final_response"])
        return

    run_interactive(threshold=args.threshold)


if __name__ == "__main__":
    main()
