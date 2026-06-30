"""
Custom AI Chatbot with Memory
Project 1 - DecodeLabs Industrial Training Kit (Generative AI)

A Flask web app that maintains an in-memory conversation history
(stateful session) and talks to Anthropic's Claude API.

Key engineering concepts implemented (per the project brief):
  1. Stateful architecture: an in-memory list (history) per session.
  2. Append every user input and model response to that history.
  3. Structural validation gate: block empty / whitespace-only input
     before it ever reaches the GenAI API (prevents 400 Bad Request).
  4. Sliding window (FIFO) pruning: when history grows past a configured
     number of turns, the oldest turns are dropped so the payload never
     blows the model's context window / token budget.
"""

import os
import uuid
from flask import Flask, render_template, request, jsonify, session
from openai import OpenAI, OpenAIError
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me")

API_KEY = os.environ.get("OPENAI_API_KEY")
MODEL_NAME = os.environ.get("MODEL_NAME", "gpt-4o-mini")
MAX_TURNS = int(os.environ.get("MAX_TURNS", 20))  # sliding window size (user+assistant pairs)
SYSTEM_PROMPT = (
    "You are a helpful, friendly AI assistant built for the DecodeLabs "
    "Generative AI training kit. Keep answers clear and concise."
)

client = OpenAI(api_key=API_KEY) if API_KEY else None

# -----------------------------------------------------------------
# In-memory store: { session_id: [ {role, content}, ... ] }
# This is the "active in-memory array" the brief asks for.
# NOTE: like local RAM storage in general, this resets if the server
# restarts (see "Ephemeral Nature of Local RAM" in the kit slides).
# For real persistence, swap this dict for a database (Postgres/Firestore).
# -----------------------------------------------------------------
CONVERSATIONS = {}


def get_session_id():
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())
    return session["session_id"]


def get_history(session_id):
    return CONVERSATIONS.setdefault(session_id, [])


def apply_sliding_window(history, max_turns=MAX_TURNS):
    """
    FIFO pruning: keep only the most recent `max_turns` message pairs
    (user+assistant) so the payload never exceeds the token budget.
    """
    max_messages = max_turns * 2
    if len(history) > max_messages:
        del history[: len(history) - max_messages]
    return history


def validate_input(text):
    """
    Structural Validation Gate: reject empty / whitespace-only payloads
    before they reach the GenAI API (avoids 400 Bad Request crashes).
    """
    return text is not None and text.strip() != ""


@app.route("/")
def index():
    get_session_id()
    return render_template("index.html", model_name=MODEL_NAME)


@app.route("/api/chat", methods=["POST"])
def chat():
    if client is None:
        return jsonify({"error": "Server is missing OPENAI_API_KEY. "
                                  "Add it to your .env file."}), 500

    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "")

    # --- Structural Validation Gate ---
    if not validate_input(user_message):
        return jsonify({"error": "Message cannot be empty."}), 400

    session_id = get_session_id()
    history = get_history(session_id)

    # 1. Ingest & Append: add the validated user input to history
    history.append({"role": "user", "content": user_message.strip()})

    # 2. Sliding window guard before transmission
    apply_sliding_window(history)

    try:
        # 3. Transmit the ENTIRE history array as the payload
        #    (system prompt prepended, since OpenAI takes it as a message, not a separate param)
        payload_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history
        response = client.chat.completions.create(
            model=MODEL_NAME,
            max_tokens=1024,
            messages=payload_messages,
        )
        assistant_text = response.choices[0].message.content
    except OpenAIError as e:
        # Roll back the unanswered user turn so history stays consistent
        history.pop()
        return jsonify({"error": f"API error: {str(e)}"}), 502
    except Exception as e:
        history.pop()
        return jsonify({"error": f"Unexpected error: {str(e)}"}), 500

    # 4. Record the model's response in history too
    history.append({"role": "assistant", "content": assistant_text})
    apply_sliding_window(history)

    return jsonify({
        "reply": assistant_text,
        "turn_count": len(history) // 2,
        "history_size": len(history),
    })


@app.route("/api/reset", methods=["POST"])
def reset():
    session_id = get_session_id()
    CONVERSATIONS[session_id] = []
    return jsonify({"status": "cleared"})


@app.route("/api/history", methods=["GET"])
def get_history_route():
    session_id = get_session_id()
    return jsonify({"history": get_history(session_id)})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
