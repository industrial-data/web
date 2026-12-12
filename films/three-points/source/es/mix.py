"""Mix the Spanish performance with the original Three Points score and effects."""
from pathlib import Path
import subprocess

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

from dialogue import DURATION, RATE, SHORT, lines, write_captions

SR = 48000
RADIO_LINES = 3 if SHORT else 7
rng = np.random.default_rng(9987)


def decode(file, rate, channels):
    data = subprocess.check_output(["ffmpeg", "-v", "error", "-i", file, "-ar", str(rate),
                                    "-ac", str(channels), "-f", "s16le", "-"])
    return np.frombuffer(data, "<i2").reshape(DURATION * rate, channels).astype("f")


def band(x, low, high):
    return sosfilt(butter(2, [low, high], "band", fs=SR, output="sos"), x)


def unit(x):
    return x / np.sqrt(np.mean(x * x) + 1e-10)


def air(t, low, high):
    return unit(band(rng.normal(size=len(t)), low, high))


def put(bus, at, x, gain, pan):
    start = round(at * SR)
    bus[start:start + len(x)] += x[:, None] * gain * np.sqrt([.5 - .5 * pan, .5 + .5 * pan])


def radio(bus, start, duration):
    # The push-to-talk clicks and short noise bursts follow the new takes.
    t = np.arange(round(.11 * SR)) / SR
    click = .58 * air(t, 500, 4600) + np.sin(2*np.pi*726*t) + .61*np.sin(2*np.pi*413*t)
    put(bus, start - .137, click * np.exp(-64*t) * np.minimum(1, t/.001), .086, -.27)
    for at, pan in [(start - .122, .31), (start + duration - .07, .24)]:
        t = np.arange(round(.18 * SR)) / SR
        put(bus, at, air(t, 650, 5400) * np.sin(np.pi*t/.18)**2, .04, pan)


def dialogue():
    dry = decode("voices.flac", RATE, 1).ravel()
    bus = np.zeros((DURATION * SR, 2), dtype="f")
    Path("takes").mkdir(exist_ok=True)
    for i, (start, stop, role, _) in enumerate(lines()):
        take = dry[round(start * RATE):round(stop * RATE)]
        active = np.flatnonzero(abs(take) > 30)
        if not len(active) or active[-1] > len(take) - .08 * RATE:
            raise ValueError(f"Missing or overlapping take {i}")
        take = take[:active[-1] + round(.05 * RATE)]
        wavfile.write(f"takes/{i:02}.wav", RATE, take.astype("<i2"))
        x = resample_poly(take, SR, RATE)
        x = unit(band(x, 76 if role == "T" else 91, 10700))
        t = np.arange(len(x)) / SR
        if i < RADIO_LINES:
            radio(bus, start, t[-1])
            x = unit(band(x, 260, 4100)) + .025 * air(t, 420, 7100)
        x = unit(np.tanh(x * (.43 if i < RADIO_LINES else .27)))
        x *= np.minimum(1, t/.005) * np.minimum(1, (t[-1]-t)/.030)
        level = .17 if i < RADIO_LINES else .188
        put(bus, start, x, level, {"E": -.095, "T": .086, "M": 0}[role])
        for delay, gain, pan in [(.024, .039, .54), (.043, .027, -.47), (.061, .018, .75)]:
            put(bus, start + delay, x, level * gain, pan)
        # Diffuse room reflections, quieter over the opening radio.
        t = np.arange(round(.36 * SR)) / SR
        for side in (-1, 1):
            ir = air(t, 210, 4650) * np.exp(-15.3*t) * np.minimum(1, t/.018)
            tail = fftconvolve(x, ir / np.linalg.norm(ir))
            put(bus, start + .013, tail, level * (.034 if i < RADIO_LINES else .06), .85*side)
    return bus


if __name__ == "__main__":
    write_captions()
    voices = dialogue()
    stem = "../../../originals/short-score-effects.flac" if SHORT else "../../originals/score-effects.flac"
    score = decode(stem, SR, 2)
    # Undo the saturation in the archived stem before applying it once to the mix.
    score = np.arctanh(np.clip(score / 30474., -.99999, .99999)) / 1.14
    for name, audio in [("dialogue-es", voices), ("mix", voices + score)]:
        wavfile.write(name + ".wav", SR, (np.tanh(audio * 1.14) * 30474).astype("<i2"))
