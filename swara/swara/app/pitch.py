"""Pitch tracking with the YIN method (de Cheveigne & Kawahara, 2002).

Idea: a sung note repeats itself every `period` samples. For each candidate
period (lag) we measure how different the signal is from a shifted copy of
itself. The first lag where that difference gets very small is the period.
"""
import numpy as np

SR = 16000           # the browser downsamples to this before uploading
WINDOW = 1024        # samples compared per frame (64 ms)
HOP = 512            # step between frames (32 ms)
FMIN, FMAX = 70, 900  # range of human singing we accept
THRESHOLD = 0.15     # lower = stricter about what counts as a clear note
MIN_RMS = 0.008      # quieter than this is treated as silence


def track(audio: np.ndarray) -> np.ndarray:
    """Return one frequency (Hz) per frame; 0 means silence or no clear pitch."""
    lag_min, lag_max = SR // FMAX, SR // FMIN
    size = WINDOW + lag_max
    if len(audio) < size:
        return np.zeros(0)

    frames = np.lib.stride_tricks.sliding_window_view(audio, size)[::HOP].astype(np.float64)
    head = frames[:, :WINDOW]

    diff = np.zeros((len(frames), lag_max + 1))
    for lag in range(1, lag_max + 1):
        diff[:, lag] = ((head - frames[:, lag:lag + WINDOW]) ** 2).sum(axis=1)

    # "Cumulative mean normalised difference": divide by the average so far,
    # which stops YIN from picking tiny lags.
    norm = np.ones_like(diff)
    running = np.cumsum(diff[:, 1:], axis=1)
    norm[:, 1:] = diff[:, 1:] * np.arange(1, lag_max + 1) / np.maximum(running, 1e-12)

    rms = np.sqrt((head ** 2).mean(axis=1))
    # Ignore anything far quieter than the singer (room noise, distant TV).
    floor = max(MIN_RMS, 0.15 * np.percentile(rms, 95))

    out = np.zeros(len(frames))
    for i, row in enumerate(norm):
        if rms[i] < floor:
            continue
        below = np.flatnonzero(row[lag_min:lag_max] < THRESHOLD)
        if len(below) == 0:
            continue
        lag = below[0] + lag_min
        while lag + 1 < lag_max and row[lag + 1] < row[lag]:  # walk to the dip
            lag += 1
        a, b, c = row[lag - 1], row[lag], row[lag + 1]
        curve = a - 2 * b + c
        shift = 0.5 * (a - c) / curve if curve else 0.0      # sub-sample accuracy
        out[i] = SR / (lag + shift)
    return out
