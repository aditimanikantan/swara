"""Everything Swara says from a template, in both languages."""

TEXT = {
    "hello": {
        "en": "Hi, I am Swara. First, sing one comfortable aaa and hold it for three seconds, after the beep.",
        "hinglish": "Namaste, main Swara hoon. Beep ke baad, apna ek aaraam wala aaa teen second tak gaaiye."},
    "sa_short": {
        "en": "I did not get enough of that. Hold one aaa a little longer and louder.",
        "hinglish": "Mujhe poora sunai nahi diya. Ek aaa thoda lamba aur zor se gaaiye."},
    "sa_unsteady": {
        "en": "Your note moved around. That is fine. Try once more, staying on one note.",
        "hinglish": "Sur thoda hil gaya, koi baat nahi. Ek hi sur par rukne ki koshish kijiye."},
    "sa_done": {
        "en": "Lovely. That is your Sa. Listen to me, then sing it back: {phrase}.",
        "hinglish": "Bahut badhiya. Yeh aapka Sa hai. Pehle suniye, phir gaaiye: {phrase}."},
    "listen": {"en": "Listen, then sing: {phrase}.", "hinglish": "Suniye, phir gaaiye: {phrase}."},
    "songs": {
        "en": "Three songs in {raga}: {titles}. Tap one on the screen to listen.",
        "hinglish": "{raga} ke teen gaane: {titles}. Sunne ke liye screen par tap kijiye."},
    "heard_nothing": {
        "en": "I could not hear the whole phrase. Say again when you are ready.",
        "hinglish": "Poora phrase sunai nahi diya. Ready hon toh boliye: phir se."},
    "perfect": {
        "en": "Beautiful, every note was in tune. Say next, or again.",
        "hinglish": "Waah, saare sur sahi lage. Boliye next, ya phir se."},
    "one_wrong": {
        "en": "{good} {note} was a little {way}. Say again, or one note.",
        "hinglish": "{good} {note} thoda {way} tha. Boliye phir se, ya ek sur."},
    "good": {"en": "{n} of {total} notes were right.", "hinglish": "{total} mein se {n} sur sahi the."},
    "high": {"en": "high", "hinglish": "upar"},
    "low": {"en": "low", "hinglish": "neeche"},
    "one_note": {
        "en": "Only {note}. Listen, then hold it.",
        "hinglish": "Sirf {note}. Suniye, phir rok kar gaaiye."},
    "note_ok": {
        "en": "Yes, that {note} is right. Say again for the full phrase.",
        "hinglish": "Haan, {note} sahi hai. Poore phrase ke liye boliye phir se."},
    "note_off": {
        "en": "{note} is still {way}. Say one note to retry, or again for the phrase.",
        "hinglish": "{note} abhi bhi {way} hai. Boliye ek sur, ya phir se."},
    "last": {
        "en": "You have done both ways. Say songs, choose another raga, or stop.",
        "hinglish": "Dono ho gaye. Boliye songs, doosra raga chuniye, ya bas."},
    "bye": {
        "en": "Well done today. Your practice card is on the screen.",
        "hinglish": "Aaj bahut accha kiya. Aapka practice card screen par hai."},
    "unknown": {
        "en": "You can say again, next, slower, one note, or stop.",
        "hinglish": "Aap bol sakte hain: phir se, next, dheere, ek sur, ya bas."},
}


def say(key: str, lang: str, **values) -> str:
    return TEXT[key]["hinglish" if lang == "hinglish" else "en"].format(**values)
