# Custom AI Chatbot with Memory
**Project 1 — DecodeLabs Generative AI Industrial Training Kit**

A stateful conversational chatbot built around OpenAI's API. It maintains
an in-memory array of the conversation history, appends every new turn to it, and
resends the full array with each request so the model stays contextually aware
across a live session.

Two interfaces are included:
- **`app.py`** — a Flask web app with a polished terminal-style chat UI (recommended).
- **`chatbot_cli.py`** — a plain terminal/CLI version of the same logic.

## Features (mapped to the project brief)

| Requirement | Implementation |
|---|---|
| Connect to a frontier LLM via official SDK | `openai` Python SDK, `client.chat.completions.create()` |
| In-memory history array | `CONVERSATIONS` dict (web) / `history` list (CLI) |
| Append every turn to preserve context | Both user and assistant turns appended each call |
| Structural validation gate | `validate_input()` blocks empty/whitespace messages before they hit the API |
| Sliding window (FIFO) pruning | `apply_sliding_window()` trims oldest turns once `MAX_TURNS` is exceeded, preventing context/token overflow |

## Setup

1. **Create a virtual environment** (recommended)
```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
```

2. **Install dependencies**
```bash
   pip install -r requirements.txt
```
   > Note: `httpx` is pinned to `0.27.2` to avoid a known compatibility issue
   > with `openai==1.54.0` (newer httpx versions removed an argument the
   > openai SDK still depends on, causing a `proxies` TypeError on startup).

3. **Configure your API key**
   Create a new file named `.env` in the project root with the following content:
   OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
   MODEL_NAME=gpt-4o-mini
   MAX_TURNS=20
   FLASK_SECRET_KEY=any-random-string
Replace `sk-xxxxxxxxxxxxxxxx` with your real key from
   platform.openai.com/api-keys.
   > Your OpenAI account needs billing/credit set up at
   > platform.openai.com/settings/organization/billing — the API has no
   > free tier. `gpt-4o-mini` is very cheap for testing (fractions of a cent
   > per message).

4. **Run the web app**
```bash
   python app.py
```
   Open **http://localhost:5000** in your browser.

   — or run the terminal version instead —
```bash
   python chatbot_cli.py
```

## Using it in VS Code

1. Open this folder in VS Code (`File > Open Folder…`).
2. Select the `venv` Python interpreter (bottom-right corner, or `Ctrl+Shift+P` →
   "Python: Select Interpreter").
3. Run `app.py` with the green ▶ Run button, or use the integrated terminal.

## Project structure
chatbot_project/
├── app.py                # Flask web server (stateful chat API + UI)
├── chatbot_cli.py         # Terminal-only version of the same chatbot
├── requirements.txt
├── .env                   # Your API key & config (create this yourself, not committed)
├── templates/
│   └── index.html         # Chat UI markup
└── static/
├── style.css           # Terminal-themed styling
└── app.js               # Frontend chat logic (fetch calls, DOM updates)
## How the memory loop works
1. User sends a message → validated (reject empty input).
2. Message appended to history `H`.
3. Sliding window trims `H` if it exceeds `MAX_TURNS`.
4. Full `H` array (with system prompt prepended) sent to OpenAI as the
   `messages` payload.
5. Model's reply appended back into `H`.
6. Repeat — each turn the model "sees" the whole rolling conversation.

## Notes on persistence

This implementation stores history in local server RAM (a Python dict / list),
which is sufficient for prototyping and for this assignment, but is **ephemeral**:
restarting the server clears all conversations. For production-grade, multi-user,
crash-safe persistence, swap `CONVERSATIONS` for a database such as PostgreSQL
(`session_id` + JSONB `message` column) or Firestore.

## Troubleshooting

- **`TypeError: Client.__init__() got an unexpected keyword argument 'proxies'`**
  — caused by an incompatible `httpx` version. Fixed by the `httpx==0.27.2`
  pin in `requirements.txt`. If you still see it, run
  `pip install "httpx==0.27.2"` manually.
- **`insufficient_quota` / 429 error** — your OpenAI account has no usable
  credit. Add billing at platform.openai.com/settings/organization/billing;
  the API is pay-as-you-go with no free tier.

## Submission checklist

- [x] Connects to a frontier LLM via official SDK
- [x] In-memory history array
- [x] Appends every turn
- [x] Input validation gate
- [x] Sliding window / FIFO pruning
- [x] Clean terminal-style interface