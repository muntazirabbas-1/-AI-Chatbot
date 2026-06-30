"""
Custom AI Chatbot with Memory — Terminal version
Project 1 - DecodeLabs Industrial Training Kit (Generative AI)

Run with:  python chatbot_cli.py

Implements:
  - In-memory history array (H)
  - Validation gate (blocks empty input)
  - Append user input + model response every turn
  - Sliding window (FIFO) pruning to avoid context overflow
  - Type 'exit' or 'quit' to end, 'reset' to clear memory
"""

import os
import sys
from openai import OpenAI, OpenAIError
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("OPENAI_API_KEY")
MODEL_NAME = os.environ.get("MODEL_NAME", "gpt-4o-mini")
MAX_TURNS = int(os.environ.get("MAX_TURNS", 20))
SYSTEM_PROMPT = "You are a helpful, friendly AI assistant. Keep answers clear and concise."


def validate_input(text):
    return text is not None and text.strip() != ""


def apply_sliding_window(history, max_turns=MAX_TURNS):
    max_messages = max_turns * 2
    if len(history) > max_messages:
        del history[: len(history) - max_messages]
    return history


def main():
    if not API_KEY:
        print("ERROR: OPENAI_API_KEY not set. Add it to your .env file.")
        sys.exit(1)

    client = OpenAI(api_key=API_KEY)
    history = []  # the in-memory conversation array (H)

    print("=" * 60)
    print(" DecodeLabs - Custom AI Chatbot with Memory (Terminal)")
    print(f" Model: {MODEL_NAME}")
    print(" Commands: 'reset' clears memory, 'exit'/'quit' ends session")
    print("=" * 60)

    while True:
        try:
            user_input = input("\nYou: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if user_input.strip().lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        if user_input.strip().lower() == "reset":
            history.clear()
            print("[Memory cleared]")
            continue

        # --- Structural Validation Gate ---
        if not validate_input(user_input):
            print("[Skipped] Message cannot be empty.")
            continue

        # 1. Append user turn
        history.append({"role": "user", "content": user_input.strip()})
        apply_sliding_window(history)

        try:
            # 2. Transmit full history payload (system message prepended)
            payload_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history
            response = client.chat.completions.create(
                model=MODEL_NAME,
                max_tokens=1024,
                messages=payload_messages,
            )
            reply = response.choices[0].message.content
        except OpenAIError as e:
            history.pop()
            print(f"[API Error] {e}")
            continue
        except Exception as e:
            history.pop()
            print(f"[Error] {e}")
            continue

        # 3. Record model response
        history.append({"role": "assistant", "content": reply})
        apply_sliding_window(history)

        print(f"\nAssistant: {reply}")
        print(f"[history turns: {len(history)//2}]")


if __name__ == "__main__":
    main()
