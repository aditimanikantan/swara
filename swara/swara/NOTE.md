# Submission note (draft: rewrite in your own words, fill every [ ])

**Who it is for, and why**
[Name the person.] They want to practise singing between classes, or without one,
and cannot tell on their own whether a note was right.
[Why you care: one true sentence.]
Voice fits because the skill itself is sound.

**What it covers**
20 Carnatic ragas (arohanam, avarohanam, both), 3 songs each to listen to.

**What broke, and what I did**
Found in testing with synthetic audio:
- "Are you done?" ended the lesson. A question can no longer trigger stop.
- A quiet singer could be cut off after 6 seconds. Lowered the loudness gate and
  removed that early stop.
- Buttons tapped while the teacher spoke did nothing, with no sign why. Now greyed out.

Still broken:
- Gamakas are not judged, so plain singing of Todi or Bhairavi can pass.
- Raga names are hard for speech recognition; the dropdown is the reliable way.
- A steady 100 Hz hum with nobody singing is read as a note, so it could become "Sa".
- One stray note before the phrase gets the first note marked wrong.
- A wrong sound shorter than about half a note goes unnoticed (the median hides it).
- Pausing over 1.5 s between notes ends the recording.
- Very loud background noise gives "I could not hear the whole phrase".

Found with a real person: [ ]

**What the tester said or did**
[ Only what really happened: where they hesitated, what they said, did they finish. ]

**With one more week**
Noise calibration before the first note, interrupting the teacher, a live pitch
line while singing, rhythm, progress across days, and tolerance tuned on real recordings.

**Tools and AI used**
Claude wrote the first version of the code, tests and this draft. [What you changed.]
Python, FastAPI, NumPy, browser Web Speech and Web Audio APIs,
[Groq openai/gpt-oss-20b, if you added a key].
