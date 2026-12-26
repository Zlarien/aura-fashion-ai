# AURA

A voice co-pilot for fashion showroom sales reps: they speak a deal, it checks stock and margin, proposes a counter-offer and drafts the confirmation email.

<p align="center"><img src="docs/demo.gif" alt="AURA demo mode: the agent pipeline turns a spoken deal for 150 trench coats into a counter-offer of 120 units at 1,350 euros, then the confirmed order updates stock and revenue" width="90%"/></p>

🇫🇷 Un copilote vocal pour les showrooms de mode : le vendeur dicte une affaire, AURA vérifie le stock et la marge, propose une contre-offre et rédige l'e-mail de confirmation.

## Try it (no API key needed)

Python 3.12.

```sh
git clone https://github.com/Zlarien/aura-fashion-ai.git
cd aura-fashion-ai/backend
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt     # macOS, Linux: .venv/bin/python
.venv/Scripts/python -m uvicorn main:app --port 8000
```

```text
[AURA] Backend ready - inventory seeded
INFO:     Application startup complete.
```

Open http://127.0.0.1:8000 and press **Shift+D**, then **Confirm Order**. Demo mode plays a full deal from pre-written data (`backend/demo_data.py`): no model is called and no microphone is needed.

### Live mode

Copy `backend/.env.example` to `backend/.env`, fill in the keys and restart the server.

| Variable | Used for |
| --- | --- |
| `GROQ_API_KEY` | the agents |
| `DEEPGRAM_API_KEY` | speech to text |
| `CARTESIA_API_KEY` | the voice reply |
| `CARTESIA_VOICE_ID` | optional, a default voice is set in the code |
| `GROQ_MODEL` | optional, default `openai/gpt-oss-120b` |

Allow the microphone and say for example: "Sophie Laurent from Galerie Verlaine wants 150 units of the Obsidian Trench at 1200 euros."

## How it works

7 agents, 4 of which form the main cascade. FastAPI, WebSockets, SQLite, Groq, Deepgram, Cartesia, and a single HTML page.

```mermaid
flowchart LR
    M[Browser mic] -->|WebSocket| S[Deepgram STT]
    S --> I[Intent router<br/>rules, no LLM]
    I --> A1[1. Extractor]
    I --> X[Side requests:<br/>stock, who wore what]
    A1 --> A2[2. Stock and margin<br/>SQLite, no LLM]
    A2 --> A3[3. Deal strategist]
    A3 -->|buyer agrees| A4[4. Copywriter]
    A3 --> T[Cartesia TTS]
```

The strategist answers ACCEPT, COUNTER, UPSELL, SUSPEND or ALTERNATIVE. Python code then checks that answer (`normalize_strategy`): quantity capped to stock, a usable price, no order when nothing can be sold. The three other agents handle stock additions, model assignments and payment receipts.

Read first:

1. [`backend/agents.py`](backend/agents.py): the agents, the intent router and the check on the strategist.
2. [`backend/main.py`](backend/main.py): the WebSocket server, orders and demo mode.
3. [`frontend/index.html`](frontend/index.html): the dashboard, no build step.

## Tests

One offline check of `normalize_strategy`, run from `backend/`:

```sh
python check_strategy.py
```

```text
OK
```

`backend/test_pipeline.py` is a manual script that sends one transcript to a running server.

## Limits

- Never deployed (`railway.toml` exists, unused).
- Demo data only: fictional buyers and catalog.
- Run it on port 8000: opened locally, the page connects to `ws://localhost:8000/ws`.
- One offline check, no test suite. Live mode depends on the model names written in the code (December 2026), and providers retire models.

## Context

Built alone in 48 hours in March 2026, for a hackathon run by Sabrina Ramonov, around a Paris Fashion Week showroom scenario, and presented with a recorded video. It is a prototype. A coding agent was used: some commits carry its co-author line.
