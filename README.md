# Swara

Voice-driven Carnatic singing tutor. FastAPI + NumPy backend, vanilla JS client, 20 ragas. Pitch is judged by signal processing; an optional LLM only interprets open-ended speech.

## Architecture

```mermaid
flowchart LR
    B["Browser<br/>app.js"] -->|"text + state<br/>POST /api/speech"| T["teacher.py<br/>state machine"]
    B -->|"PCM + x-state<br/>POST /api/sing"| P["pitch.py<br/>YIN"]
    P --> T
    T <--> G["grading.py"]
    T -.->|"unmatched speech"| L["llm.py"]
    T -->|"reply JSON"| B
```

| Module | Responsibility |
|---|---|
| `static/app.js` | STT, TTS, note synthesis, recording, 16 kHz int16 downsampling |
| `app/main.py` | Routes, state validation, 45 s audio cap, static files |
| `app/teacher.py` | Lesson state, command rules, practice card |
| `app/pitch.py` | YIN pitch tracking |
| `app/grading.py` | Sa detection, note alignment, scoring |
| `app/music.py` | Swara and frequency maths |
| `app/ragas.py` | Scales, songs, raga name matching |
| `app/words.py` | English and Hinglish reply templates |
| `app/llm.py` | OpenAI-compatible intent classification and short answers |

## Workflow

1. `GET /api/start` returns a greeting and initial state.
2. The user hums one note; its median pitch becomes Sa.
3. The client plays the phrase, records the reply and posts it to `/api/sing`.
4. The server grades each note. After two failed attempts it drills the worst one.
5. Commands go to `/api/speech`: regex rules first, then the LLM if unmatched.
6. `stop` returns a practice card.

Turns are half-duplex: the mic is closed while the app makes sound.

## Audio pipeline

- **Pitch:** YIN on 16 kHz audio, 1024-sample window, 512 hop, 70–900 Hz, threshold 0.15.
- **Silence gate:** RMS below `max(0.008, 0.15 × P95)` is discarded.
- **Alignment:** dynamic programming splits voiced frames into ordered, contiguous blocks, one per note (at least 5 frames), independent of tempo.
- **Octave:** shifts of −2 to +2 are tried; one is applied to the whole phrase.
- **Scoring:** trimmed median offset per block; within ±50 cents passes.

## API

| Endpoint | Input |
|---|---|
| `GET /api/start` | `lang`, `raga` |
| `GET /api/ragas` | none |
| `POST /api/speech` | JSON `{state, text}` |
| `POST /api/sing?mode=sa\|phrase` | mono int16 PCM body, `x-state` header |

The server is stateless: the client sends lesson state with each turn.

## Setup

Requires Python 3.10+.

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt python-dotenv
cp .env.example .env    # LLM_API_KEY is optional
uvicorn app.main:app --env-file .env
```

Open https://swara-brown.vercel.app/ (voice commands need Chrome or Edge).

## Tests

```bash
pip install pytest && python -m pytest
python tests/e2e_browser.py   # needs a running server and Playwright with Chromium
```

## Limitations

No gamaka or rhythm grading. A pause over 1.5 s ends recording. Background noise and stray notes can skew marks.
