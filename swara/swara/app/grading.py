"""Turn a pitch track into per-note marks. No AI here: just arithmetic."""
import numpy as np

from .music import freq

TOLERANCE = 50     # cents; within half a semitone counts as correct
MIN_FRAMES = 5     # each note must cover at least ~160 ms
MAX_ERR = 300      # cap so one slide or squeak cannot dominate the alignment
MIN_VOICED = 10


def find_sa(f0: np.ndarray):
    """The student hums one comfortable note; its median pitch becomes Sa."""
    voiced = f0[f0 > 0]
    if len(voiced) < 25:               # under ~0.8 s of clear singing
        return None, "short"
    mid = np.median(voiced)
    spread = np.median(np.abs(1200 * np.log2(voiced / mid)))
    if spread > 80:
        return None, "unsteady"
    return float(mid), None


def align(err: np.ndarray):
    """Split frames into consecutive blocks, one per note, with least total error.

    err[n, t] = error if frame t belonged to note n. Because this follows the
    order of notes and not the clock, singing slower or faster is fine.
    """
    notes, frames = err.shape
    total = np.concatenate([np.zeros((notes, 1)), np.cumsum(err, axis=1)], axis=1)
    cost = np.full((notes + 1, frames + 1), np.inf)
    start = np.zeros((notes + 1, frames + 1), dtype=int)
    cost[0, 0] = 0
    for n in range(1, notes + 1):
        best, best_s = np.inf, 0
        for t in range(MIN_FRAMES, frames + 1):
            s = t - MIN_FRAMES
            value = cost[n - 1, s] - total[n - 1, s]
            if value < best:
                best, best_s = value, s
            cost[n, t] = best + total[n - 1, t]
            start[n, t] = best_s
    blocks, t = [], frames
    for n in range(notes, 0, -1):
        s = start[n, t]
        blocks.append((s, t))
        t = s
    return blocks[::-1], cost[notes, frames]


def grade(f0: np.ndarray, sa_hz: float, semitones: list):
    """Return (marks, None) or (None, reason)."""
    voiced = f0[f0 > 0]
    if len(voiced) < max(MIN_VOICED, MIN_FRAMES * len(semitones)):
        return None, "short"
    targets = np.array([freq(sa_hz, s) for s in semitones])
    raw = 1200 * np.log2(voiced[None, :] / targets[:, None])

    # The student may sing the whole phrase an octave up or down. Try each and
    # keep the best; one shift for all notes, so Sa and upper Sa stay distinct.
    best = None
    for octave in (0, -1, 1, -2, 2):
        shifted = raw - 1200 * octave
        blocks, total = align(np.minimum(np.abs(shifted), MAX_ERR))
        if best is None or total < best[0]:
            best = (total, blocks, shifted)
    _, blocks, shifted = best

    marks = []
    for n, (s, e) in enumerate(blocks):
        part = shifted[n, s:e]
        trim = len(part) // 5           # skip the slide into and out of a note
        off = float(np.median(part[trim:len(part) - trim]))
        verdict = "ok" if abs(off) <= TOLERANCE else ("high" if off > 0 else "low")
        marks.append({"semitones": semitones[n], "cents": round(off), "verdict": verdict})
    return marks, None
