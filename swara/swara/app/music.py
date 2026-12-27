"""Swara maths. A note is stored as semitones above the student's own Sa."""
import math

# Carnatic swarasthanas used by the ragas here; S' is the upper Sa.
SWARAS = {"S": 0, "R1": 1, "R2": 2, "G2": 3, "G3": 4, "M1": 5, "M2": 6, "P": 7,
          "D1": 8, "D2": 9, "N2": 10, "N3": 11, "S'": 12}
SYLLABLES = {"S": "Sa", "R": "Ri", "G": "Ga", "M": "Ma", "P": "Pa", "D": "Da", "N": "Ni"}
WESTERN = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def spoken(name: str) -> str:
    """'R1' is read aloud as 'Ri'; the number only matters on screen."""
    return ("upper " if name.endswith("'") else "") + SYLLABLES[name[0]]


def freq(sa_hz: float, semitones: int) -> float:
    return sa_hz * 2 ** (semitones / 12)


def cents(f: float, target: float) -> float:
    """Distance in cents (100 cents = one semitone). Positive = too high."""
    return 1200 * math.log2(f / target)


def western_name(hz: float) -> str:
    midi = round(69 + 12 * math.log2(hz / 440))
    return f"{WESTERN[midi % 12]}{midi // 12 - 1}"
