"""Verify every video timestamp and audio packet. Export player stills and a cut review sheet."""

import json
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise
from pathlib import Path

import av
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent
work = root / "work"
src = work / "original"
if not src.exists():
    src = root.parents[1] / "three-points"
original = src / "watch/widescreen.mp4"
alt = root / "Three Points - Blender.mp4"
edl = json.loads((src / "source/timeline.json").read_text())
assert len(edl) == 60 and edl[-1][0] == 280


def audio(file, seconds=280):
    digest = sha256()
    stamps = []
    with av.open(str(file)) as movie:
        assert len(movie.streams.audio) == 1
        stream = movie.streams.audio[0]
        assert stream.duration * stream.time_base == seconds
        for packet in movie.demux(audio=0):
            if packet.size:
                stamps.append((packet.pts * packet.time_base, packet.duration * packet.time_base))
                digest.update(bytes(packet))
        # MP4 remuxing can use a different number of chapter ticks per second.
        chapters = [
            (c["start"] * c["time_base"], c["end"] * c["time_base"], c["metadata"]["title"])
            for c in movie.chapters()
        ]
    return digest.hexdigest(), stamps, chapters


def check_transitions(steps, markers):
    """Catch hard cuts and flashes anywhere in the 16-frame handles."""
    peaks = []
    for frame in markers[1:-1]:
        window = steps[frame - 16 : frame + 17]
        peak = int(np.argmax(window)) + frame - 16
        peaks.append((round(float(steps[peak]), 2), peak))
    # Mean absolute change on the 8-bit picture, excluding subtitle areas.
    # The moving gauge and chart fades can reach 14. Most hard cuts exceed 25.
    assert max(peaks)[0] < 17, ("Abrupt picture change", max(peaks))
    print(len(peaks), "transitions checked. Largest luma change and frame", max(peaks))


def thumbnails():
    scenes = [1.9, 6.15, 37.5, 113.2, 169.7, 172.32, 238.3, 264.4]
    with av.open(str(alt)) as movie:
        for i, t in enumerate(scenes):
            movie.seek(round(t * 1e6))
            frame = next(f for f in movie.decode(video=0) if f.time >= t)
            frame.to_image().crop((0, 135, 1920, 945)).resize(
                (448, 189), Image.Resampling.LANCZOS
            ).save(root / "assets" / f"shot-{i}.jpg", quality=91)
    # Four active picture areas from the actual screening file.
    review = Image.new("RGB", (1446, 614), "#091016")
    with av.open(str(alt)) as movie:
        for i, t in enumerate([37.85, 6.15, 169.86, 264.4]):
            movie.seek(round(t * 1e6))
            frame = next(f for f in movie.decode(video=0) if f.time >= t)
            view = frame.to_image().crop((0, 135, 1920, 945))
            review.paste(
                view.resize((720, 304), Image.Resampling.LANCZOS), (726 * (i % 2), 310 * (i // 2))
            )
    review.save(root / "assets" / "review.jpg", quality=95)
    models = Image.new("RGB", (1920, 1080), "#010305")
    with av.open(str(alt)) as movie:
        for i, t in enumerate([146, 152.75, 188.5, 193]):
            movie.seek(round(t * 1e6))
            frame = next(f for f in movie.decode(video=0) if f.time >= t)
            models.paste(frame.to_image().resize((960, 540), Image.Resampling.LANCZOS),
                         (960 * (i % 2), 540 * (i // 2)))
    models.save(root / "assets" / "model-review.jpg", quality=95)
    for name, file in [("old", original), ("new", alt)]:
        with av.open(str(file)) as movie:
            movie.seek(6_000_000)
            frame = next(f for f in movie.decode(video=0) if f.time >= 6.15)
            frame.to_image().resize((1024, 576), Image.Resampling.LANCZOS).save(
                root / "assets" / f"poster-{name}.jpg", quality=93
            )


def check():
    before = audio(original)
    after = audio(alt)
    assert before == after, "Audio payloads, timestamps or chapters changed"
    print("Identical AAC packets", len(after[1]), after[0], after[2], flush=True)
    cuts = [round(row[0] * 24) for row in edl]
    mids = {(a + b) // 2: i for i, (a, b) in enumerate(pairwise(cuts))}
    cues = json.loads((src / "source/cues.json").read_text())
    assert len(cues) == 89
    shots = set()
    samples = []
    steps = [0]
    previous = None
    sheet = Image.new("RGB", (5 * 352, 12 * 198), "#091016")
    with av.open(str(alt)) as movie:
        stream = movie.streams.video[0]
        stream.cctx.thread_type = "AUTO"
        assert (stream.cctx.width, stream.cctx.height) == (1920, 1080)
        assert stream.average_rate == 24 and stream.duration * stream.time_base == 280
        for n, f in enumerate(movie.decode(video=0)):
            assert f.pts * f.time_base == Fraction(n, 24), (n, f.pts, f.time_base)
            if n in mids:
                j = mids[n]
                shots.add(j)
                sheet.paste(f.to_image().resize((352, 198)), (j % 5 * 352, j // 5 * 198))
            pixels = np.frombuffer(f.planes[0], dtype=np.uint8).reshape(1080, -1)
            picture = pixels[135:945:8, :1920:8].astype(np.int16)
            if previous is not None:
                steps.append(np.abs(picture - previous).mean())
            previous = picture
            y = pixels[160:910:12, :1920:12]
            samples.append((np.mean(y), np.std(y)))
            # The lower matte contains only the original dialogue captions.
            expected = any(start <= n / 24 < end for start, end, *_ in cues)
            visible = np.count_nonzero(pixels[978:1041, :1920] > 115) > 70
            assert expected == visible, ("Caption timing mismatch", n)
            # Tom's close-up. No red flags before "Wait", then highlight each
            # large residual before the bass hit at 152.706 seconds.
            if n in (152 * 24 + 6, 152 * 24 + 12):
                chart = f.to_ndarray(format="rgb24")[370:758, 144:582]
                r, g, b = chart.transpose(2, 0, 1)
                red = (r > 185) & (g < 116) & (b < 140)
                if n == 152 * 24 + 6:
                    assert not red.any(), "Early tree error reveal"
                else:
                    check_misses(red)
        assert n == 6719 and len(shots) == 59
        assert min(s for m, s in samples[18:-36]) > 4, "Blank interior video frame"
    check_transitions(steps, cuts)
    work.mkdir(exist_ok=True)
    sheet.save(work / "all-shots.jpg", quality=93)
    print("Verified 6,720 decoded frames, 24 fps, 59 cuts and 89 caption timings")
    print("File bytes", alt.stat().st_size)
    thumbnails()


def check_misses(red, radius=14):
    data = json.loads((src / "source/graph/res.json").read_text())
    temp, flow, observed = (np.array(data[key]) for key in "tfy")
    leaf = np.select([temp >= 66.47194, flow < 371.89801, flow < 507.17065], [0, 1, 2], 3)
    means = np.bincount(leaf, weights=observed) / np.bincount(leaf)
    flags = np.abs(observed - means[leaf]) >= 1.8
    assert flags.sum() == 16
    x = np.rint((flow - 190) / 420 * red.shape[1]).astype(int)
    y = np.rint((77 - temp) / 35 * red.shape[0]).astype(int)
    assert red[y[flags], x[flags]].all(), "Missing tree errors"
    # Nearby samples can overlap. Bound every red pixel to a flagged point.
    mask = np.zeros_like(red)
    for u, v in zip(x[flags], y[flags]):
        mask[max(0, v-radius):v+radius+1, max(0, u-radius):u+radius+1] = True
    assert not red[~mask].any(), "Unexpected red flags"
    print("Verified 16 tree errors on the word Wait")


if __name__ == "__main__":
    check()
