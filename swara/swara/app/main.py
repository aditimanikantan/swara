import json
from pathlib import Path
from typing import Literal

import numpy as np
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ValidationError

from . import music, pitch, teacher
from .ragas import RAGAS

app = FastAPI(title="Swara")
MAX_BYTES = pitch.SR * 2 * 45          # 45 s of 16-bit mono


Swara = Literal[tuple(music.SWARAS)]


class State(BaseModel):
    """Validates what the browser sends back, so bad input gets a 400, not a crash."""
    lang: str = "en"
    raga: Literal[tuple(RAGAS)] = teacher.DEFAULT_RAGA
    sa: float | None = Field(None, gt=40, lt=1000)
    lesson: int = Field(0, ge=0, lt=len(teacher.PARTS))
    beat: float = Field(0.8, ge=0.3, le=2)
    weak: Swara | None = None
    single: Swara | None = None
    fails: int = 0
    history: list[list[tuple[str, int]]] = []


class Turn(BaseModel):
    state: State
    text: str = Field(max_length=500)


@app.get("/api/start")
def start(lang: str = "en", raga: str = teacher.DEFAULT_RAGA):
    return teacher.start(lang, raga)


@app.get("/api/ragas")
def ragas():
    return list(RAGAS)


@app.post("/api/speech")
async def speech(turn: Turn):
    return await teacher.on_speech(turn.state.model_dump(), turn.text)


@app.post("/api/sing")
async def sing(request: Request, mode: str):
    """Body: raw 16 kHz mono int16 audio. State travels in a header."""
    try:
        state = State(**json.loads(request.headers.get("x-state", "{}"))).model_dump()
    except (ValueError, TypeError, ValidationError):
        raise HTTPException(400, "bad state")
    body = await request.body()
    if len(body) > MAX_BYTES or len(body) % 2:
        raise HTTPException(400, "bad audio")
    f0 = pitch.track(np.frombuffer(body, dtype="<i2") / 32768.0)
    if mode == "sa" or state["sa"] is None:
        return teacher.on_sa(state, f0)
    return teacher.on_phrase(state, f0)


app.mount("/", StaticFiles(directory=Path(__file__).parent.parent / "static", html=True))
