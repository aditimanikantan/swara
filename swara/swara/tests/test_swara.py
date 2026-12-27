import asyncio
import json

import numpy as np
import pytest
from fastapi.testclient import TestClient

from app import grading, music, pitch, teacher
from app.main import app
from app.ragas import RAGAS, find_in

SA = 196.0


def voice(hz, seconds=0.8, harmonics=(1, .6, .4, .2), noise=0.004, vibrato=15):
    """A crude fake singer: harmonics, a little vibrato and hiss."""
    t = np.arange(int(seconds * pitch.SR)) / pitch.SR
    f = hz * 2 ** (vibrato / 1200 * np.sin(2 * np.pi * 5 * t))
    phase = 2 * np.pi * np.cumsum(f) / pitch.SR
    wave = sum(a * np.sin((k + 1) * phase) for k, a in enumerate(harmonics))
    rng = np.random.default_rng(int(hz))
    return 0.2 * wave + noise * rng.standard_normal(len(t))


def sing(semitones, sa=SA, durations=None, off=None):
    off = off or [0] * len(semitones)
    durations = durations or [0.8] * len(semitones)
    return np.concatenate([voice(music.freq(sa, s) * 2 ** (c / 1200), d)
                           for s, c, d in zip(semitones, off, durations)])


def verdicts(audio, notes, sa=SA):
    marks, problem = grading.grade(pitch.track(audio), sa, notes)
    assert problem is None
    return [m["verdict"] for m in marks]


@pytest.mark.parametrize("hz", [82, 110, 196, 330, 660])
def test_pitch_accuracy(hz):
    f0 = pitch.track(voice(hz))
    assert abs(music.cents(np.median(f0[f0 > 0]), hz)) < 10


def test_strong_second_harmonic_is_not_an_octave_error():
    f0 = pitch.track(voice(150, harmonics=(.4, 1, .3)))
    assert abs(music.cents(np.median(f0[f0 > 0]), 150)) < 15


def test_silence_and_noise_have_no_pitch():
    assert not pitch.track(np.zeros(16000)).any()
    assert not pitch.track(0.05 * np.random.default_rng(1).standard_normal(16000)).any()


def test_correct_phrase():
    assert verdicts(sing([0, 2, 4]), [0, 2, 4]) == ["ok"] * 3


def test_flat_note_is_located():
    assert verdicts(sing([0, 2, 4], off=[0, -90, 0]), [0, 2, 4]) == ["ok", "low", "ok"]


def test_uneven_tempo_is_fine():
    audio = sing([0, 2, 4, 2, 0], durations=[1.4, .4, .9, .4, 1.2])
    assert verdicts(audio, [0, 2, 4, 2, 0]) == ["ok"] * 5


def test_other_octave_is_fine():
    assert verdicts(sing([0, 4, 7], sa=SA * 2), [0, 4, 7]) == ["ok"] * 3


def test_monotone_is_not_passed():
    assert verdicts(sing([0, 0, 0]), [0, 2, 4])[1:] != ["ok", "ok"]


def test_missing_last_note_is_not_passed():
    assert verdicts(sing([0, 2]), [0, 2, 4])[2] == "low"


def test_sa_rejects_short_and_wobbly():
    assert grading.find_sa(pitch.track(voice(SA, 0.4)))[1] == "short"
    assert grading.find_sa(pitch.track(sing([0, 7, 12])))[1] == "unsteady"


@pytest.mark.parametrize("text,intent", [
    ("again please", "again"), ("ek sur", "one_note"), ("thoda dheere", "slower"),
    ("bas", "stop"), ("phir se", "again"), ("फिर से", "again"), ("next", "next")])
def test_rules(text, intent):
    assert teacher.match_rule(text) == intent


def test_long_question_is_not_a_command():
    assert teacher.match_rule("why do I always go flat on the next note up") is None


def test_question_does_not_end_lesson():
    assert teacher.match_rule("are you done") is None
    assert teacher.match_rule("I am done") == "stop"


def pcm(audio):
    return (np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes()


def test_raga_data():
    assert len(RAGAS) == 20
    for raga in RAGAS.values():
        up = [music.SWARAS[n] for n in raga["arohanam"]]
        down = [music.SWARAS[n] for n in raga["avarohanam"]]
        assert up == sorted(up) and down == sorted(down, reverse=True)
        assert up[0] == 0 and up[-1] == 12 and down[0] == 12 and down[-1] == 0
        assert len(raga["songs"]) == 3


@pytest.mark.parametrize("name", list(RAGAS))
def test_every_raga_can_be_sung_and_graded(name):
    notes = [music.SWARAS[n] for n in RAGAS[name]["arohanam"] + RAGAS[name]["avarohanam"]]
    assert verdicts(sing(notes, durations=[0.5] * len(notes)), notes) == ["ok"] * len(notes)
    assert find_in(f"teach me {name} please") == name


def test_spoken_variants_of_raga_names():
    assert find_in("thodi") == "Todi"
    assert find_in("sankara bharanam") == "Shankarabharanam"
    assert find_in("suddha saveri") == "Shuddha Saveri"
    assert find_in("saveri") == "Saveri"
    assert find_in("next please") is None


def test_whole_lesson_over_http():
    client = TestClient(app)
    out = client.get("/api/start?raga=Mohanam").json()
    assert out["listen"] == "sa" and len(client.get("/api/ragas").json()) == 20

    def send(audio):
        return client.post(f"/api/sing?mode={out['listen'] or 'phrase'}", content=pcm(audio),
                           headers={"x-state": json.dumps(out["state"])}).json()

    def say(text):
        return client.post("/api/speech", json={"state": out["state"], "text": text}).json()

    out = send(voice(SA, 3))
    assert out["sa_name"] == "G3" and out["target"] == "S R2 G3 P D2 S'"
    out = send(sing([0, 2, 4, 7, 9, 12], off=[0, 100, 0, 0, 0, 0]))
    assert out["state"]["weak"] == "R2"
    out = say("next")
    assert out["target"] == "S' D2 P G3 R2 S"
    out = say("songs")
    assert "Nannu Palimpa" in out["say"] and out["listen"] is None
    out = say("teach me Kalyani")
    assert out["raga"]["name"] == "Kalyani" and out["part"] == "arohanam"
    out = say("stop")
    assert "R2: 0/1 in tune (tends high)" in out["card"]


def test_bad_input_is_rejected():
    client = TestClient(app)
    assert client.post("/api/sing?mode=sa", content=b"abc").status_code == 400
    assert client.post("/api/sing?mode=sa", content=b"", headers={"x-state": '{"lesson":99}'}).status_code == 400


def test_llm_answer_is_used_and_bad_answer_is_safe(monkeypatch):
    async def chat(*args):
        return {"intent": "chat", "reply": "Breathe from your belly."}

    async def broken(*args):
        return None

    question = "how should I breathe while I am singing this"
    monkeypatch.setattr(teacher.llm, "understand", chat)
    assert asyncio.run(teacher.on_speech(teacher.new_state(), question))["say"].startswith("Breathe")
    monkeypatch.setattr(teacher.llm, "understand", broken)
    assert "again" in asyncio.run(teacher.on_speech(teacher.new_state(), question))["say"]
