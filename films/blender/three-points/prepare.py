"""Prepare face-only UV assets and a timed mouth control track from the original edition."""

from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json
import numpy as np
import av

root = Path(__file__).resolve().parent
src = root / "work/original"
work = root / "work"
assets = root / "assets"
assets.mkdir(exist_ok=True)


def faces():
    import cv2

    for name, digest in [
        ("base.obj", "8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c"),
        ("system.zip", "b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107"),
    ]:
        assert sha256((work / name).read_bytes()).hexdigest() == digest
    vt, quads, uv = [], [], []
    for line in (work / "base.obj").read_text().splitlines():
        if line.startswith("vt "):
            vt.append([float(c) for c in line.split()[1:3]])
        if line.startswith("f "):
            pairs = [p.split("/") for p in line.split()[1:]]
            quads.append([int(p[0]) - 1 for p in pairs])
            uv.append([vt[int(p[1]) - 1] for p in pairs])
            if len(quads) == 13378:
                break
    for sex, age in [("female", "young"), ("male", "middleage")]:
        a = json.loads((src / "source" / (sex + ".json")).read_text())
        v = np.array(a["vertices"])
        assert all(q[:3] == f for q, f in zip(quads, a["faces"][::2]))
        use = np.min(v[np.array(quads), 1], axis=1) > a["joints"]["joint-l-eye"][1] - 1.74
        qs = np.array(quads, dtype="i4")[use]
        st = np.array(uv, dtype="f4")[use]
        np.savez_compressed(assets / (sex + ".npz"), quads=qs, uv=st)
        file = f"skins/{age}_caucasian_{sex}/{age}_lightskinned_{sex}_diffuse.png"
        pixels = cv2.imdecode(np.frombuffer(ZipFile(work / "system.zip").read(file), np.uint8), 1)
        h, w = pixels.shape[:2]
        mask = np.zeros((h, w), np.uint8)
        for q in st:
            cv2.fillConvexPoly(mask, ((q * [1, -1] + [0, 1]) * [w, h]).astype(np.int32), 255)
        pixels[cv2.dilate(mask, np.ones((25, 25), np.uint8)) == 0] = [95, 129, 160]
        cv2.imwrite(str(assets / (sex + ".jpg")), pixels, [cv2.IMWRITE_JPEG_QUALITY, 96])


def voice(short=False):
    duration = 2808 if short else 6720
    script = "vertical/dialog.json" if short else "lock.json"
    with av.open(str(src / "watch" / ("short.mp4" if short else "widescreen.mp4"))) as video:
        stream = np.concatenate([f.to_ndarray().mean(axis=0) for f in video.decode(audio=0)])
    rms = np.sqrt(np.mean(stream[: duration * 2000].reshape(-1, 2000) ** 2, axis=1))
    tracks = {c: np.zeros(duration) for c in "ET"}
    for start, end, c, *_ in json.loads((src / "source" / script).read_text()):
        if c not in tracks:
            continue
        i, j = round(start * 24), round(end * 24)
        rms_line = rms[i:j]
        scaled = (rms_line - rms_line.min()) / (
            np.percentile(rms_line, 94) - rms_line.min() + 0.001
        )
        tracks[c][i:j] = np.clip(scaled, 0, 1)
    np.savez_compressed(
        assets / ("short-speech.npz" if short else "speech.npz"),
        **{k: np.convolve(a, [0.17, 0.66, 0.17], "same").astype("f4") for k, a in tracks.items()},
    )


if __name__ == "__main__":
    faces()
    voice()
    voice(True)
