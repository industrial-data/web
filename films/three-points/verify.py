"""Smoke-test both picture formats and audio lengths after a check build."""
import json
from pathlib import Path
from wave import open as wave_open
from PIL import Image

root = Path(__file__).resolve().parent / "work"
for folder, mix, seconds, frame, size in [
    (root, "mix.wav", 280, "review/18.jpg", (1920, 1080)),
    (root / "vertical", "final-mix.wav", 117, "still/60.jpg", (1080, 1920)),
]:
    with wave_open(str(folder / mix)) as wav:
        assert wav.getnframes() == seconds * 48000
        assert wav.getnchannels() == 2 and wav.getframerate() == 48000
    with Image.open(folder / frame) as image:
        assert image.size == size
        image.verify()
    for a,b,_,_,take in json.loads((folder / "dialog.json").read_text()):
        assert (folder / take).is_file()
        assert 0 <= a < b <= seconds
    cc = json.loads((folder / "cues.json").read_text())
    assert all(0 <= a < b <= seconds for a,b,*_ in cc)
    print(f"Checked {frame}, {seconds} s audio, {len(cc)} captions and all takes.")
for f in ["East-Quay", "Column-Deck", "Morning-Shift", "Control-Room"]:
    with (root / "scenes" / (f+".glb")).open("rb") as model:
        assert model.read(4) == b"glTF"
