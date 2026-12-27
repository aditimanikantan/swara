# Swara: a singing teacher that actually listens

You talk to it. Pick one of 20 Carnatic ragas; it plays the arohanam and avarohanam in *your* key, you sing them back, and it tells you
which note was off and by how much, drills that note, and ends with a practice card.

## Run

    python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env          # optional: add a free key from console.groq.com
    uvicorn app.main:app --env-file .env

Open http://localhost:8000 in Chrome. Voice commands need Chrome (or Edge); other
browsers can use the buttons.

To let someone try it on their phone, the page needs HTTPS. Either:

- `cloudflared tunnel --url http://localhost:8000` (temporary link from your laptop), or
- any Python host. Build: `pip install -r requirements.txt`.
  Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Set `LLM_API_KEY` there.

## How it works

| Step | Where |
|---|---|
| Speech to text, text to speech, note playback, recording | `static/app.js` (browser) |
| Pitch detection (YIN) | `app/pitch.py` |
| Aligning your singing to the phrase, marking notes | `app/grading.py` |
| Lesson flow, commands, practice card | `app/teacher.py` |
| The 20 ragas: scales and 3 songs each | `app/ragas.py` |
| Open questions only (prompt is in this file) | `app/llm.py` |

## Trade-offs

- **Code judges pitch, not the LLM.** A language model given a transcript cannot
  know whether you were in tune, so it is never asked.
- **Commands are matched by rules first.** Faster, free, and works without a key.
- **Half-duplex.** You cannot interrupt. The mic is closed while Swara makes sound.
- **Browser speech engine.** Free and simple; quality varies, and Chrome sends the
  command audio to its speech service. Singing audio goes only to this app's server.
- **No accounts or database.** Lesson state travels with each request.

## Left out

Rhythm grading, gamakas, teaching the songs themselves (they are listening links),
instruments, progress across days.

Scales are plain swara positions. Songs marked "please check" in the app were not
confirmed against a web source; have a musician check the whole list.

## Tests

    pip install pytest && python -m pytest
    python tests/e2e_browser.py   # server running; needs `pip install playwright`
                                  # and `playwright install chromium`
