"""Conform consecutive Blender frames and high-resolution inserts to the original edit."""

import argparse
import hashlib
import json
import os
import subprocess as sp
import time
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import imageio_ffmpeg
import numpy as np

from conform import action, plate, plates

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"
BASE = Path(os.environ.get("ORIGINAL", WORK / "original")).resolve()
VIDEO = BASE / "watch/widescreen.mp4"
OUT = ROOT / "Three Points - Blender.mp4"
EDL = json.loads((BASE / "source/timeline.json").read_text())
CLIPS = WORK / ("full-cuts" if os.getenv("FRAMES") == "full" else "clean-cuts")
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
cv.setNumThreads(2)


@lru_cache
def optics(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = (x / (w * 0.5) - 1) ** 2 + 0.75 * (y / (h * 0.5) - 1) ** 2
    return np.clip(1.02 - 0.145 * edge, 0, 1)


@lru_cache
def tone(day):
    # Split the cool ambient light from warm practicals. Retain the neutral highlights.
    values = np.arange(256, dtype=np.float32)
    xx = [0, 24, 64, 128, 192, 236, 255]
    curves = (
        (
            [3, 18, 58, 125, 183, 229, 253],
            [3, 15, 55, 126, 192, 238, 254],
            [3, 13, 51, 127, 198, 245, 255],
        )
        if day
        else (
            [10, 23, 67, 133, 201, 245, 255],
            [5, 18, 60, 126, 194, 238, 254],
            [1, 11, 45, 113, 187, 244, 255],
        )
    )
    return (
        np.array([np.interp(values, xx, row) for row in curves], np.uint8)
        .T.reshape(1, 256, 3)
        .copy()
    )


def grade(a, i):
    h, w = a.shape[:2]
    mask = optics(w, h)
    day = i >= 48
    b = cv.LUT(a, tone(day))
    detail = cv.GaussianBlur(b, (5, 5), 1.1)
    b = cv.addWeighted(b, 1.31, detail, -0.31, 0)
    # A gentle diffusion filter around bright reflections and lamp filaments.
    small = cv.resize(b, (w // 4, h // 4), interpolation=cv.INTER_AREA)
    bright = cv.subtract(small, (158, 158, 158, 0))
    spread = cv.addWeighted(
        cv.GaussianBlur(bright, (15, 15), 3), 0.45, cv.GaussianBlur(bright, (39, 39), 8), 0.54, 0
    )
    b = cv.add(b, cv.resize(spread, (w, h), interpolation=cv.INTER_LINEAR))
    return np.clip(b * mask[:, :, None], 0, 255).astype(np.uint8)


def travel(image, progress, amount, x=0.5, y=0.5, output=None):
    """One continuous change of framing on a single plate. No motion estimation."""
    h, w = image.shape[:2]
    W, H = output or (w, h)
    u = progress if amount > 0 else 1 - progress
    ease = u * u * (3 - 2 * u)
    z = 1 + abs(amount) * (0.65 * u + 0.35 * ease)
    transform = np.asarray(
        [[W * z / w, 0, W * (1 - z) * x], [0, H * z / h, H * (1 - z) * y]], dtype=np.float64
    )
    return cv.warpAffine(
        image, transform, (W, H), flags=cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE
    )


def path(f):
    return WORK / os.getenv("FRAMES", "frames") / f"view-{f:04d}.jpg"


def bounds(i):
    return round(EDL[i][0] * 24) + 1, round(EDL[i + 1][0] * 24)


def inputs(i):
    if i in action or os.getenv("FRAMES") == "full":
        first, last = bounds(i)
        return [path(f) for f in range(first, last + 1)]
    return [plate(i)]


def read(file, shot):
    image = cv.imread(str(file))
    if image is None:
        raise ValueError(f"Unreadable Blender render {file}")
    return grade(image, shot)


def pictures(i, keys, edge=None):
    first, last = bounds(i)
    count = last - first + 1
    positions = range(count) if edge is None else [edge % count]
    if len(keys) == count:
        for k in positions:
            yield read(keys[k], i)
        return
    assert len(keys) == 1 and i not in action
    src = read(keys[0], i)
    if i in plates:
        # Keep lettering and structural edges rigid throughout these small moves.
        amt = {
            2: 0.087,
            9: 0.082,
            12: 0.054,
            14: 0.09,
            43: 0.055,
            46: -0.062,
            47: 0.061,
            50: 0.076,
            51: -0.068,
            52: -0.087,
            58: -0.068,
        }[i]
        for k in positions:
            yield travel(src, k / (count - 1), amt, output=(1920, 810))
    else:
        # Let the original animated graphics carry the movement over a fixed set.
        for _ in positions:
            yield src


def neighbours(i, cuts):
    """Take the last outgoing and first incoming exposures in pipe order."""
    if i:
        yield i - 1, -1
    if i + 2 < len(cuts):
        yield i + 1, 0


def sources(i, cuts, files):
    return files(i) + [files(j)[edge] for j, edge in neighbours(i, cuts)]


def encode(i, tmp, cuts, files, frames, short=False):
    # Send the actual neighbouring camera edges before the take. They may be
    # different sizes. The editor scales each once, before graphics or captions.
    edges = [next(frames(j, files(j), edge)) for j, edge in neighbours(i, cuts)]
    images = frames(i, files(i))
    first = next(images)
    initial = [*edges, first]
    sizes = [image.shape[1::-1] for image in initial]
    env = dict(os.environ, FFMPEG=FFMPEG, ORIGINAL=str(BASE), FILM_LANG="en")
    args = [os.getenv("NODE", "node"), str(ROOT / "edit.cjs"), str(i), json.dumps(sizes), str(tmp)]
    if short:
        args.append("--portrait")
    with sp.Popen(args, stdin=sp.PIPE, env=env) as proc:
        for image in initial:
            proc.stdin.write(cv.cvtColor(image, cv.COLOR_BGR2RGBA).data)
        for image in images:
            assert image.shape == first.shape
            proc.stdin.write(cv.cvtColor(image, cv.COLOR_BGR2RGBA).data)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError(f"Picture editor failed on cut {i}")


def edit(i):
    first, last = bounds(i)
    missing = [file for file in sources(i, EDL, inputs) if not file.is_file()]
    if missing:
        raise ValueError(f"Missing {len(missing)} frames for shot {i}, beginning at {missing[0]}")
    clip = CLIPS / f"{i:02d}.mp4"
    tmp = clip.with_suffix(".partial.mp4")
    encode(i, tmp, EDL, inputs, pictures)
    tmp.replace(clip)
    print("Cut", i, EDL[i][1], last - first + 1, "frames", flush=True)


def join():
    assert (
        hashlib.sha256(VIDEO.read_bytes()).hexdigest()
        == "a3e0f354c18695096426584685e2478300805dd00f9a864d0766a9ec149f058c"
    ), "English reference has changed"
    assemble(CLIPS, len(EDL) - 1, VIDEO, OUT)


def assemble(folder, count, reference, output):
    listing = folder / "edit.txt"
    listing.write_text("".join(f"file '{i:02d}.mp4'\n" for i in range(count)))
    # An explicit frame rate removes millisecond rounding from the concat demuxer.
    sp.run(
        [
            FFMPEG,
            "-v",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(listing),
            "-i",
            str(reference),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_metadata",
            "1",
            "-map_chapters",
            "1",
            "-c",
            "copy",
            "-bsf:v",
            "setts=pts=round(PTS*24*TB)/(24*TB):dts=round(DTS*24*TB)/(24*TB)",
            "-movflags",
            "+faststart",
            str(output.with_suffix(".partial.mp4")),
        ],
        check=True,
    )

    output.with_suffix(".partial.mp4").replace(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("indices", type=int, nargs="*")
    parser.add_argument(
        "--watch", action="store_true", help="Assemble shots as Blender finishes them"
    )
    parser.add_argument("--join", action="store_true")
    options = parser.parse_args()
    CLIPS.mkdir(exist_ok=True, parents=True)
    if options.join:
        join()
    else:
        todo = set(options.indices or range(len(EDL) - 1))
        while todo:
            ready = [
                i
                for i in sorted(todo)
                if all(p.exists() and p.stat().st_size > 0 for p in sources(i, EDL, inputs))
            ]
            if not ready:
                if options.watch:
                    time.sleep(3)
                    continue
                raise RuntimeError(f"Missing final frames for {sorted(todo)}")
            for i in ready:
                clip = CLIPS / f"{i:02d}.mp4"
                stale = not clip.exists() or any(
                    p.stat().st_mtime > clip.stat().st_mtime for p in sources(i, EDL, inputs)
                )
                if not options.watch or stale:
                    edit(i)
                todo.remove(i)
        if not options.indices:
            join()
