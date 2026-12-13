"""Conform the English Short directly from unletterboxed Cycles frames."""

import argparse
import hashlib
import time

import cv2 as cv

from conform import (
    cache,
    fixed,
    length,
    portrait_file,
    root,
    takes,
    vertical,
    vertical_live,
    vertical_stills,
    wide,
    widened_frame,
)
from finish import assemble, encode, read, sources, travel

reference = cache / "original/watch/short.mp4"
film = root / "Three Points - Short.mp4"
clips = cache / "short-cuts"
# Raw full-rate handles and locked backgrounds beneath the original charts.
crop_x = {
    0: 0.495,
    6: 0.363,
    7: 0.50,
    10: 0.515,
    11: 0.518,
    14: 0.72,
    15: 0.5,
    17: 0.56,
    18: 0.32,
    21: 0.57,
    22: 0.52,
}


def files(i):
    n = length(vertical, i)
    if i in vertical_live | vertical_stills:
        return [portrait_file(i, k) for k in range(1 if i in vertical_stills else n)]
    shot, offset = takes[i]
    if i in fixed:
        return [widened_frame(shot, 0)]
    assert offset >= 0 and offset + n <= length(wide, shot), i
    return [widened_frame(shot, offset + k) for k in range(n)]


def vertical_crop(frame, i):
    h, w = frame.shape[:2]
    width = round(h * 9 / 16)
    left = round(w * crop_x[i] - width / 2)
    assert 0 <= left and left + width <= w
    return cv.resize(frame[:, left : left + width], (576, 1024), interpolation=cv.INTER_CUBIC)


def pictures(i, keys, edge=None):
    n = length(vertical, i)
    positions = range(n) if edge is None else [edge % n]
    wide_shot = takes[i][0]
    if i in vertical_stills:
        src = read(keys[0], wide_shot)
        amt = {
            2: 0.087,
            3: 0.094,
            4: 0.075,
            23: 0.092,
            27: 0.092,
            28: -0.068,
            32: -0.086,
            34: -0.055,
        }[i]
        for k in positions:
            yield travel(src, k / (n - 1), amt)
    elif i in fixed:
        image = vertical_crop(read(keys[0], wide_shot), i)
        for _ in positions:
            yield image
    else:
        assert len(keys) == n
        for k in positions:
            image = read(keys[k], wide_shot)
            if i not in vertical_live:
                image = vertical_crop(image, i)
            yield image


def cut(i):
    dest = clips / f"{i:02d}.mp4"
    tmp = dest.with_suffix(".partial.mp4")
    encode(i, tmp, vertical, files, pictures, True)
    tmp.replace(dest)
    print("Short", i, vertical[i][1], length(vertical, i), "frames", flush=True)


def join():
    assert (
        hashlib.sha256(reference.read_bytes()).hexdigest()
        == "a81602844982ef31af413d957608b8a201e37901f8521a1a3c812b89cfe8006d"
    )
    assemble(clips, len(vertical) - 1, reference, film)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("indices", nargs="*", type=int)
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--join", action="store_true")
    options = parser.parse_args()
    clips.mkdir(exist_ok=True)
    if options.join:
        join()
        return
    todo = set(options.indices or range(len(vertical) - 1))
    while todo:
        ready = [
            i
            for i in sorted(todo)
            if all(f.is_file() and f.stat().st_size > 0 for f in sources(i, vertical, files))
        ]
        if not ready:
            if options.watch:
                time.sleep(3)
                continue
            raise RuntimeError(f"Missing Short takes {sorted(todo)}")
        for i in ready:
            dest = clips / f"{i:02d}.mp4"
            if (
                not options.watch
                or not dest.exists()
                or any(
                    p.stat().st_mtime > dest.stat().st_mtime for p in sources(i, vertical, files)
                )
            ):
                cut(i)
            todo.remove(i)
    if not options.indices:
        join()


if __name__ == "__main__":
    main()
