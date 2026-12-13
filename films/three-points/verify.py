"""Smoke-test both picture formats and audio lengths after a check build."""
import json
import os
from pathlib import Path
from wave import open as wave_open
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent / "work"
legacy = os.getenv("LEGACY_AUDIO") == "1" or os.getenv("REVOICE") == "1"
for folder, prefix, seconds, frame, size in [
    (root, "", 280, "review/18.jpg", (1920, 1080)),
    (root / "vertical", "final-", 117, "still/60.jpg", (1080, 1920)),
]:
    def read(stem):
        with wave_open(str(folder / f"{prefix}{stem}.wav")) as wav:
            assert wav.getnframes() == seconds * 48000
            assert wav.getnchannels() == 2 and wav.getframerate() == 48000
            assert wav.getsampwidth() == 2
            return np.frombuffer(wav.readframes(wav.getnframes()), "<i2").reshape(-1, 2)

    voices = read("dialogue")
    bed = read("score-effects")
    mix = read("mix")
    if not legacy:
        # A dub must recover the same music and effects when dialogue is removed.
        assert np.array_equal(np.subtract(mix, voices, dtype=np.int32), bed)
    with Image.open(folder / frame) as image:
        assert image.size == size
        image.verify()
    for a,b,_,_,take in json.loads((folder / "dialog.json").read_text()):
        if legacy:
            assert (folder / take).is_file()
        assert 0 <= a < b <= seconds
        assert np.max(np.abs(voices[round(a*48000):round(b*48000)])) > 100, (a, b)
    cc = json.loads((folder / "cues.json").read_text())
    assert all(0 <= a < b <= seconds for a,b,*_ in cc)
    print(f"Checked {frame}, {seconds} s audio, separate stems and {len(cc)} captions.")
for f in ["East-Quay", "Column-Deck", "Morning-Shift", "Control-Room"]:
    with (root / "scenes" / (f+".glb")).open("rb") as model:
        assert model.read(4) == b"glTF"
