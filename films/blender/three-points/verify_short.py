"""Audit the portrait export against the English Short and make the inspection strip."""

import json
from fractions import Fraction
from itertools import pairwise

import av
import numpy as np
from PIL import Image

from conform import cache, root, src, vertical
from verify import audio, check_misses, check_transitions

reference = cache / "original/watch/short.mp4"
film = root / "Three Points - Short.mp4"
cues = json.loads((src / "vertical/cues.json").read_text())
assert len(cues) == 55 and len(vertical) == 36 and vertical[-1][0] == 117


def dialogue_bar(plane):
    # The original speaker mark is 42 by 6 pixels. It eases upward six pixels
    # at each cue. Check local contrast as well as color-independent brightness.
    band = plane[1268:1299, 94:124].mean(axis=1)
    return any(
        band[j : j + 4].min() > 154 and band[j : j + 4].mean() > max(band[j - 5], band[j + 8]) + 27
        for j in range(9, 18)
    )


def inspect(path):
    markers = [round(row[0] * 24) for row in vertical]
    mids = {(a + b) // 2: i for i, (a, b) in enumerate(pairwise(markers))}
    picks = {round(t * 24): i for i, t in enumerate((2.5, 34.75, 56.35, 60.75, 85.4))}
    models = {round(t * 24): i for i, t in enumerate((50, 51.25, 62.875, 65.875, 68))}
    charts = Image.new("RGB", (len(models) * 409 - 4, 720), "#081018")
    strip = Image.new("RGB", (5 * 274 - 4, 480), "#081018")
    sheet = Image.new("RGB", (7 * 218, 5 * 386), "#081018")
    errors = []
    steps = [0]
    previous = None
    with av.open(str(path)) as movie:
        stream = movie.streams.video[0]
        stream.cctx.thread_type = "AUTO"
        assert (stream.cctx.width, stream.cctx.height) == (1080, 1920)
        assert stream.average_rate == 24 and stream.duration * stream.time_base == 117
        for n, f in enumerate(movie.decode(video=0)):
            assert f.pts * f.time_base == Fraction(n, 24), (n, f.pts, f.time_base)
            if n in mids:
                j = mids[n]
                sheet.paste(
                    f.to_image().resize((216, 384), Image.Resampling.LANCZOS),
                    (j % 7 * 218, j // 7 * 386),
                )
            if n in picks:
                strip.paste(
                    f.to_image().resize((270, 480), Image.Resampling.LANCZOS), (picks[n] * 274, 0)
                )
            if n in models:
                charts.paste(
                    f.to_image().resize((405, 720), Image.Resampling.LANCZOS), (models[n] * 409, 0)
                )
            # The Short has its own "Wait" at 50.815 s and larger dots than the close-up.
            if n in (50 * 24 + 19, 51 * 24):
                chart = f.to_ndarray(format="rgb24")[744:1118, 211:915]
                r, g, b = chart.transpose(2, 0, 1)
                red = (r > 185) & (g < 116) & (b < 140)
                if n < 51 * 24:
                    assert not red.any(), "Early Short error reveal"
                else:
                    check_misses(red, radius=17)
            plane = np.frombuffer(f.planes[0], dtype=np.uint8).reshape(1920, -1)
            picture = plane[140:1240:8, :1080:8].astype(np.int16)
            if previous is not None:
                steps.append(np.abs(picture - previous).mean())
            previous = picture
            if 5 < n < 2790:
                assert np.std(plane[140:1600:14, :1080:14]) > 3, ("Blank frame", n)
            visible = dialogue_bar(plane)
            expected = any(a <= n / 24 < b for a, b, *_ in cues)
            if visible != expected:
                errors.append((n, expected))
        assert n + 1 == 2808 and len(mids) == 35
    assert not errors, ("Caption timing", len(errors), errors[:15])
    check_transitions(steps, markers)
    return strip, sheet, charts


def thumbnails():
    scenes = [2.5, 7, 34.75, 56.35, 60.75, 70.5, 77, 85.4]
    for name, file in [("old", reference), ("new", film)]:
        with av.open(str(file)) as movie:
            for i, t in enumerate(scenes):
                movie.seek(round(t * 1e6))
                f = next(f for f in movie.decode(video=0) if f.time >= round(t * 24) / 24)
                image = f.to_image()
                if not i:
                    image.resize((540, 960), Image.Resampling.LANCZOS).save(
                        root / f"assets/short-poster-{name}.jpg", quality=93
                    )
                if name == "old":
                    break
                top = [416, 430, 514, 506, 455, 510, 495, 483][i]
                image.crop((0, top, 1080, top + 696)).resize(
                    (324, 209), Image.Resampling.LANCZOS
                ).save(root / f"assets/short-shot-{i}.jpg", quality=92)


def check():
    before = audio(reference, 117)
    assert before == audio(film, 117), "Audio payloads, timestamps or chapters changed"
    with av.open(str(reference)) as a, av.open(str(film)) as b:
        for field in ("title", "comment"):
            assert a.metadata[field] == b.metadata[field], field
    print("Identical AAC packets", len(before[1]), before[0], flush=True)
    strip, sheet, charts = inspect(film)
    charts.save(root / "assets/short-model-review.jpg", quality=95)
    strip.save(root / "assets/short-review.jpg", quality=95)
    sheet.save(cache / "short-shots.jpg", quality=94)
    thumbnails()
    print("Verified 2,808 decoded frames, 24 fps, 35 cuts and 55 caption timings")
    print("File bytes", film.stat().st_size)


if __name__ == "__main__":
    check()
