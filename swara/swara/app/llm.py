"""Optional LLM, used only for open-ended speech the rules do not understand.

Works with any OpenAI-compatible API (Groq by default). Without a key the app
still runs; it just cannot answer free-form questions.
"""
import json
import logging
import os

import httpx

INTENTS = ["again", "next", "slower", "faster", "one_note", "new_sa", "start", "stop", "chat"]

PROMPT = """You are Swara, a warm, patient singing teacher for a beginner.
The student's words come from speech recognition and may contain mistakes.
Reply with JSON only: {"intent": one of %s, "reply": string}
- Pick a command intent if they are asking for that action; then reply may be "".
- Use "chat" for questions or feelings; reply in at most 2 short spoken sentences, in %s.
- You cannot hear audio. Never judge their singing; only the measured results below are true.
- If asked about something unrelated to music, gently return to the lesson.
Lesson state: %s"""


async def understand(text: str, lang: str, context: dict):
    key = os.getenv("LLM_API_KEY")
    if not key:
        return None
    language = "Hinglish written in Latin script" if lang == "hinglish" else "simple English"
    body = {
        "model": os.getenv("LLM_MODEL", "openai/gpt-oss-20b"),
        "messages": [
            {"role": "system", "content": PROMPT % (INTENTS, language, json.dumps(context))},
            {"role": "user", "content": text[:500]},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.3,
    }
    url = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1") + "/chat/completions"
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            res = await client.post(url, json=body, headers={"Authorization": f"Bearer {key}"})
            res.raise_for_status()
            data = json.loads(res.json()["choices"][0]["message"]["content"])
        if data.get("intent") not in INTENTS:
            return None
        return {"intent": data["intent"], "reply": str(data.get("reply", ""))[:400]}
    except (httpx.HTTPError, KeyError, ValueError, AttributeError, TypeError) as exc:
        logging.warning("LLM call failed: %r", exc)
        return None
