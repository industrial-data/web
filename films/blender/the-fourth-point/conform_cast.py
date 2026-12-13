"""Trim Film II's clean negative to the dialogue, keeping source order and real pixels."""

from plan import *
import numpy as np
from pathlib import Path
import cv2 as cv
import subprocess as sp
import imageio_ffmpeg as ff
import csv

film2 = HERE.parent / "ten-high"
cuts = [
    round(t * 24)
    for t, *_ in json.load(open(film2.resolve().parents[1] / "ten-high/source/timeline.json"))
]
prior = np.load(film2 / "work/speech.npz")
dialogue = np.load(HERE / "assets/speech.npz")
out = HERE / "assets/East Quay selects.mp4"
trims = {}


def match(i, shot):
    # One uninterrupted source interval per shot. Prefer native speed. Align the
    # start to the speaker's energy and keep the rest of the camera move intact.
    a, b = cuts[shot : shot + 2]
    n = CUTS[i + 1] - CUTS[i]
    lo, hi = {
        92: (0, 86),
        94: (84, 130),
        97: (51, 130),
        93: (0, 106),
        96: (48, 172),
        98: (121, 220),
    }.get(i, (0, b - a))
    energies = {k: dialogue[k][CUTS[i] : CUTS[i + 1]] for k in "ATEM"}
    k = max(energies, key=lambda k: energies[k].sum())
    y = energies[k]
    x = prior[k][a:b]
    if hi - lo >= n:
        offsets = range(lo, hi - n + 1)
        j = min(
            offsets,
            key=lambda j: (
                float(np.mean((x[j : j + n] - y) ** 2))
                + 0.012 * abs((2 * j + n - lo - hi) / max(1, hi - lo))
            ),
        )
        return a + 1 + np.arange(j, j + n, dtype=float)
    return np.linspace(a + lo + 1, a + hi, n)


cv.setNumThreads(3)


def gradient_frames(indices):
    # Fill fractional times only when the archived take is shorter than its cue.
    # Warp both real adjacent exposures to a common time, using dense motion.
    last = {}
    flow = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
    for value in indices:
        v = int(value)
        t = value - v
        last = {k: im for k, im in last.items() if k >= v}
        for n in {v, math.ceil(value)}:
            if n not in last:
                raw = cv.imread(str(film2 / f"work/frames/view-{n:04d}.jpg"))
                assert raw is not None, n
                last[n] = cv.resize(raw, (1152, 486), interpolation=cv.INTER_CUBIC)
        if t < 1e-6:
            yield last[v]
            continue
        a, b = last[v], last[v + 1]
        l, r = [
            cv.cvtColor(cv.resize(im, (576, 243), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY)
            for im in (a, b)
        ]
        yy, xx = np.mgrid[:486, :1152]
        dest = np.dstack((xx, yy)).astype("f")

        def warp(im, x, y, s):
            d = cv.resize(flow.calc(x, y, None), (1152, 486))
            return cv.remap(
                im,
                dest - np.float32(2 * s) * d,
                None,
                cv.INTER_CUBIC,
                borderMode=cv.BORDER_REFLECT_101,
            )

        yield cv.addWeighted(warp(a, l, r, t), 1 - t, warp(b, r, l, 1 - t), t, 0)


if __name__ == "__main__":
    cmd = [
        ff.get_ffmpeg_exe(),
        "-y",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        "1152x486",
        "-r",
        "24",
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "6",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "fast",
        "-crf",
        "15",
        "-maxrate",
        "3900k",
        "-bufsize",
        "7800k",
        "-g",
        "24",
        "-movflags",
        "+faststart",
        str(out),
    ]
    pos = 0
    with sp.Popen(cmd, stdin=sp.PIPE) as proc, open(HERE / "assets/selects.csv", "w") as f:
        writer = csv.writer(f)
        writer.writerow(["shot", "source_shot", "blender_frame", "source_frame", "reel_frame"])
        for i, s in STOCK.items():
            src = match(i, s)
            assert all(cuts[s] < int(v) <= cuts[s + 1] for v in src)
            assert min(np.diff(src)) > 0.49 and max(np.diff(src)) < 1.001
            trims[i] = [pos, len(src)]
            for j, (v, img) in enumerate(zip(src, gradient_frames(src), strict=True)):
                # A continuous optical push separates repeated angles in the cut.
                h, w = img.shape[:2]
                u = j / (len(src) - 1)
                z = 1 + (i % 4) * 0.026 + 0.043 * (u if i % 2 else 1 - u)
                if i in (94, 97, 98):
                    z += 0.18
                cx = 0.32 if i == 98 else 0.67 if i in (94, 97) else 0.5
                t = np.array(
                    [[1152 * z / w, 0, 1152 * (1 - z) * cx], [0, 486 * z / h, 486 * (1 - z) * 0.44]]
                )
                proc.stdin.write(cv.warpAffine(img, t, (1152, 486), flags=cv.INTER_CUBIC).data)
                writer.writerow([i, s, span(i)[0] + j, round(v, 6), pos + 1])
                pos += 1
            print(i, s, pos, flush=True)
        proc.stdin.close()
        assert proc.wait() == 0
    (HERE / "assets/reel.json").write_text(json.dumps(trims, indent=2))
    print(out.stat().st_size)
