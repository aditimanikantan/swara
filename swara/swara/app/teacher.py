"""The lesson: a small state machine. Code decides; the LLM only interprets.

The browser holds `state` and sends it back each turn, so the server keeps
nothing in memory and any number of copies of it can run side by side.
"""
import re

from . import grading, llm, music
from .ragas import RAGAS, find_in
from .words import say

# Checked in order; first match wins. Includes Hindi script for hi-IN speech.
RULES = [
    ("stop", r"\b(stop|bye|done|finish|bas|band karo|khatam)\b|बस|बंद"),
    ("songs", r"\b(songs?|kritis?|gaana|gana)\b|गाना|गाने"),
    ("new_sa", r"\b(change|new|reset) (my )?sa\b|\bsa (badlo|change)\b"),
    ("one_note", r"\b(one|single) note\b|\bek (sur|swar)\b|एक (सुर|स्वर)"),
    ("slower", r"\b(slow|slower|slowly|dheere|dhire)\b|धीरे"),
    ("faster", r"\b(fast|faster|jaldi|tez)\b|तेज|जल्दी"),
    ("next", r"\b(next|aage|agla)\b|आगे|अगला"),
    ("again", r"\b(again|repeat|retry|once more|phir|fir|dobara)\b|फिर|दोबारा"),
    ("start", r"\b(start|ready|yes|ok|okay|haan|chalo)\b|हाँ|चलो"),
]


def match_rule(text: str):
    text = text.lower().strip()
    if len(text.split()) > 6:      # long sentences are questions, not commands
        return None
    intent = next((name for name, pattern in RULES if re.search(pattern, text)), None)
    # "are you done?" must not end the lesson: a question never counts as stop.
    if intent == "stop" and re.match(r"(are|is|am|did|have|can|what|why|how|kya|kyun|kaise)\b", text):
        return None
    return intent


PARTS = ["arohanam", "avarohanam", "both"]
QUESTION = re.compile(r"\s*(what|why|how|is|are|who|which|does|tell me about|kya|kyun|kaise)\b", re.I)
DEFAULT_RAGA = "Mayamalavagowla"    # the raga beginners usually start with


def new_state(lang="en", raga=DEFAULT_RAGA) -> dict:
    return {"lang": lang, "raga": raga, "sa": None, "lesson": 0, "beat": 0.8,
            "weak": None, "single": None, "fails": 0, "history": []}


def reply(state, text, play=None, listen=None, **extra):
    """play: frequencies for the browser to sound. listen: 'sa' or 'phrase'."""
    raga = RAGAS[state["raga"]]
    extra["raga"] = {k: raga[k] for k in ("name", "arohanam", "avarohanam", "songs", "gamaka")}
    extra["part"] = PARTS[state["lesson"]]
    return {"say": text, "play": play or [], "beat": state["beat"],
            "listen": listen, "state": state, **extra}


def phrase(state):
    """The swara names to sing now."""
    if state["single"] is not None:
        return [state["single"]]
    raga, part = RAGAS[state["raga"]], PARTS[state["lesson"]]
    if part == "both":
        return raga["arohanam"] + raga["avarohanam"]
    return raga[part]


def shown(notes):
    return " ".join(notes)


def present(state, key="listen", prefix=""):
    notes, lang = phrase(state), state["lang"]
    if state["single"] is not None:
        text = say("one_note", lang, note=music.spoken(notes[0]))
    else:
        part = PARTS[state["lesson"]]
        label = "arohanam and avarohanam" if part == "both" else part
        text = say(key, lang, phrase=f"{state['raga']} {label}")
    return reply(state, f"{prefix} {text}".strip(),
                 play=[music.freq(state["sa"], music.SWARAS[n]) for n in notes],
                 listen="phrase", target=shown(notes))


def start(lang, raga=DEFAULT_RAGA):
    state = new_state(lang, raga if raga in RAGAS else DEFAULT_RAGA)
    return reply(state, say("hello", lang), listen="sa")


def choose(state, raga):
    state.update(raga=raga, lesson=0, weak=None, single=None, fails=0)
    if state["sa"] is None:
        return reply(state, say("hello", state["lang"]), listen="sa")
    return present(state)


async def on_speech(state, text):
    raga = None if QUESTION.match(text) else find_in(text)
    if raga:
        return choose(state, raga)
    intent, chat = match_rule(text), ""
    if intent is None:
        context = {"sa_found": bool(state["sa"]), "raga": state["raga"], "current_phrase": shown(phrase(state)),
                   "recent_results": state["history"][-3:]}
        result = await llm.understand(text, state["lang"], context)
        if result is None:
            return reply(state, say("unknown", state["lang"]))
        intent, chat = result["intent"], result["reply"]
    if intent == "chat":
        return reply(state, chat or say("unknown", state["lang"]))
    return act(state, intent)


def act(state, intent):
    lang = state["lang"]
    if intent == "stop":
        return reply(state, say("bye", lang), card=practice_card(state))
    if intent == "songs":
        songs = RAGAS[state["raga"]]["songs"]
        titles = ", ".join(s["title"].split(" (")[0] for s in songs)
        return reply(state, say("songs", lang, raga=state["raga"], titles=titles))
    if state["sa"] is None or intent == "new_sa":
        state["sa"], state["single"] = None, None
        return reply(state, say("hello", lang), listen="sa")
    if intent == "one_note":
        state["single"] = state["weak"] if state["weak"] is not None else phrase(state)[0]
        return present(state)
    state["single"] = None
    if intent == "next":
        if state["lesson"] == len(PARTS) - 1:
            return reply(state, say("last", lang))
        state["lesson"] += 1
        state["weak"], state["fails"] = None, 0
    elif intent == "slower":
        state["beat"] = min(1.6, round(state["beat"] + 0.3, 1))
    elif intent == "faster":
        state["beat"] = max(0.5, round(state["beat"] - 0.3, 1))
    return present(state)


def on_sa(state, f0):
    sa, problem = grading.find_sa(f0)
    if problem:
        return reply(state, say(f"sa_{problem}", state["lang"]), listen="sa")
    state["sa"] = sa
    out = present(state, "sa_done")
    out["sa_name"] = music.western_name(sa)
    return out


def on_phrase(state, f0):
    lang, target = state["lang"], phrase(state)
    marks, problem = grading.grade(f0, state["sa"], [music.SWARAS[n] for n in target])
    if problem:
        return reply(state, say("heard_nothing", lang))

    for m, name in zip(marks, target):
        m["name"] = name
    state["history"] = (state["history"] + [[[m["name"], m["cents"]] for m in marks]])[-30:]
    wrong = [m for m in marks if m["verdict"] != "ok"]

    if state["single"] is not None:
        m = marks[0]
        key = "note_off" if wrong else "note_ok"
        way = say(m["verdict"], lang) if wrong else ""
        return reply(state, say(key, lang, note=music.spoken(m["name"]), way=way), marks=marks)

    if not wrong:
        state["weak"], state["fails"] = None, 0
        return reply(state, say("perfect", lang), marks=marks)

    # Correct one thing at a time: the worst note.
    worst = max(wrong, key=lambda m: abs(m["cents"]))
    state["weak"] = worst["name"]
    state["fails"] += 1
    good = say("good", lang, n=len(marks) - len(wrong), total=len(marks))
    text = say("one_wrong", lang, good=good, note=music.spoken(worst["name"]), way=say(worst["verdict"], lang))
    out = reply(state, text, marks=marks)
    if state["fails"] >= 2:        # stuck: drill the weak note without being asked
        state["fails"], state["single"] = 0, state["weak"]
        out = present(state, prefix=good)
        out["marks"] = marks
    return out


def practice_card(state) -> str:
    stats = {}
    for attempt in state["history"]:
        for name, off in attempt:
            stats.setdefault(name, []).append(off)
    lines = ["SWARA PRACTICE CARD"]
    if not stats:
        return "\n".join(lines + ["No notes recorded yet."])
    lines.append(f"Your Sa: {music.western_name(state['sa'])}" if state["sa"] else "")
    lines.append(f"Phrases sung: {len(state['history'])}")
    rows = []
    for name, offs in stats.items():
        hits = sum(abs(o) <= grading.TOLERANCE for o in offs)
        rows.append((hits / len(offs), name, hits, len(offs), sum(offs) / len(offs)))
    rows.sort()
    for _, name, hits, total, avg in rows:
        lean = "" if abs(avg) <= 20 else (" (tends high)" if avg > 0 else " (tends low)")
        lines.append(f"{name}: {hits}/{total} in tune{lean}")
    weakest = rows[0]
    if weakest[0] < 1:
        lines.append(f"Practise today: hold {weakest[1]} for 5 seconds, 5 times, then Sa to {weakest[1]}.")
    else:
        lines.append("Practise today: repeat your last phrase slowly, 5 times.")
    return "\n".join(l for l in lines if l)
