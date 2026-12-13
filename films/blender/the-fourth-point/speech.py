"""Frame envelopes for the new performance and trims of the archived takes."""

from plan import *
import numpy as np
from soundtrack import decode


def amplitude(x):
    rms = np.sqrt(np.mean(x.astype(float).reshape(-1, 2000) ** 2, axis=1))
    return np.convolve(np.clip((rms - 0.003) / 0.17, 0, 1), [0.17, 0.66, 0.17], "same")


if __name__ == "__main__":
    levels = amplitude(decode(HERE / "soundtrack/dialogue-en.flac").mean(axis=1) / 32768)
    voices = {k: np.zeros(CUTS[-1]) for k in "LAEMT"}
    for a, b, k, _ in json.load(open(REFERENCE / "work/dialogue.json")):
        r = slice(round(a * 24), round((b + 0.12) * 24))
        voices[k][r] = levels[r]
    np.savez_compressed(HERE / "assets/speech.npz", **voices)
