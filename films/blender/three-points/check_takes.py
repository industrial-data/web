"""Audit camera handles before encoding. Requires the Cycles render cache."""

from collections import Counter
import sys

import numpy as np
from PIL import Image

from conform import (
    live,
    portrait_motion,
    portrait_file,
    vertical,
    wide,
    widened_frame,
    bounds,
    handle,
    length,
    takes,
    action,
    vertical_live,
)


def inspect(paths):
    # Compare consecutive frames within the take only. Compression, reflections
    # and turns can all change the score. An outlier calls for a visual check.
    dimensions = set()
    prev = None
    deltas = []
    for path in paths:
        with Image.open(path) as src:
            dimensions.add(src.size)
            src.draft("L", (90, 52))
            scaled = src.convert("L").resize((96, 54))
            pixels = np.asarray(scaled, dtype=np.float32)
        if prev is not None:
            deltas.append(float(np.abs(pixels - prev).mean()))
        prev = pixels
    assert len(dimensions) == 1, ("Camera format changed", dimensions, paths[0])
    assert min(deltas) > 0, ("Repeated frame", paths[1 + deltas.index(0)])
    # Large isolated jumps can expose a stray handle from the next shot.
    smooth = np.convolve(np.pad(deltas, 4, mode="edge"), np.ones(9) / 9, mode="valid")
    score = deltas / (smooth + 0.07)
    j = int(np.argmax(score))
    return score[j], paths[j + 1].name, dimensions.pop()


def check(partial=False):
    for script, units in ((wide, live), (vertical, portrait_motion)):
        shots = []
        sizes = Counter()
        for ids in units.values():
            for i in ids:
                n = length(script, i)
                if script is wide:
                    frames = [widened_frame(i, j) for j in range(n)]
                else:
                    frames = [portrait_file(i, j) for j in range(n)]
                    lo, hi = handle(i)
                    a, b = bounds(wide, takes[i][0])
                    # The locked head pose in shot 16 and the lead-in to
                    # the pressure replay are the two extra camera handles.
                    assert lo >= a - (30 if i == 20 else 0) and hi <= b + (4 if i == 16 else 0)
                assert len(set(frames)) == n
                if partial and not all(f.is_file() for f in frames):
                    continue
                ratio, at, size = inspect(frames)
                shots.append((round(float(ratio), 2), i, at))
                sizes[size] += n
        print("Widescreen" if script is wide else "Short portrait cameras", len(shots), dict(sizes))
        print("Largest local changes", sorted(shots, reverse=True)[:5], flush=True)
    # The other six moving portrait shots are continuous extracts of these
    # same full-rate widescreen takes. The remaining shots are inserts.
    from conform import vertical_stills, fixed

    shared = set(range(len(vertical) - 1)) - vertical_live - vertical_stills - fixed
    for i in shared:
        source, offset = takes[i]
        assert source in action and 0 <= offset <= length(wide, source) - length(vertical, i)
    print(
        "Other moving Short shots",
        sorted(shared),
        sum(length(vertical, i) for i in shared),
        "frames",
    )


if __name__ == "__main__":
    check("--partial" in sys.argv)
