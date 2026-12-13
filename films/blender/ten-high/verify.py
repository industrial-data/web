"""Decode the delivery, test every caption, audit cut edges and compare audio packets."""

import hashlib, sys, os
from fractions import Fraction
import numpy as np
from PIL import Image, ImageDraw
import av
from plan import *

sys.path.insert(1, str(HERE.parent))
import handoff

source = CACHE / "original.mp4"
film = HERE / "Ten High - Blender.mp4"
captions = json.loads((REFERENCE / "work/cues.json").read_text())
assert len(captions) == 111 and captions == handoff.captions(ORIGINAL / "captions")


def sound(file):
    digest = hashlib.sha256()
    stamps = []
    with av.open(str(file)) as movie:
        (a,) = movie.streams.audio
        assert a.codec_context.sample_rate == 48000 and a.codec_context.channels == 2
        assert a.duration * a.time_base == 372
        for p in movie.demux(a):
            if p.size:
                stamps.append(
                    (p.pts * p.time_base, p.dts * p.time_base, p.duration * p.time_base, p.size)
                )
                digest.update(bytes(p))
        chapters = [
            (c["start"] * c["time_base"], c["end"] * c["time_base"], c["metadata"]["title"])
            for c in movie.chapters()
        ]
        metadata = [movie.metadata.get(k) for k in ("title", "artist", "comment")]
    return digest.hexdigest(), stamps, chapters, metadata


def luma(f):
    y = f.planes[0]
    return np.frombuffer(y, dtype="u1", count=f.height * y.line_size).reshape(f.height, -1)[
        :, : f.width
    ]


def audit():
    for k in ("edit.cjs", "timeline.json", "data.json", "screens.cjs"):
        assert (REFERENCE / "source" / k).read_bytes() == (ORIGINAL / "source" / k).read_bytes()
    assert (
        hashlib.sha256(source.read_bytes()).hexdigest()
        == "b4edf663d191fb95973dd6ced27806b6ceeaa438959ce05e9287d43840679856"
    )
    reference = sound(film)
    original = sound(source)
    assert reference[0] != original[0] and reference[2:] == original[2:]
    assert reference[:2] == sound(CACHE / "mix.m4a")[:2]
    master = CACHE / "Ten High - master.mp4"
    assert sound(master) == reference
    with av.open(str(master)) as movie:
        (v,) = movie.streams.video
        assert (v.frames, v.average_rate, v.duration * v.time_base) == (8928, 24, 372)
        assert (v.width, v.height) == (1920, 1080)
        count = 0
        for p in movie.demux(v):
            if p.size:
                assert p.pts * p.time_base == Fraction(count, 24)
                count += 1
        assert count == 8928
    print(
        "AAC", reference[0], "packets", len(reference[1]), "chapters", len(reference[2]), flush=True
    )
    data = json.loads((ORIGINAL / "source/data.json").read_text())
    b = data["runs"][-1]
    assert [r["id"] for r in data["runs"] if r["quality"] == "High-Solvent"] == list(range(62, 72))
    assert b["solvent"] == 5.28 and b["bounds"] == [0, 47, 76, 111]
    assert [i for i, t in enumerate(b["temperature"]) if t is None] == [4, 5, 6, 7]
    assert len(b["alignedTemp"]) == 3 and all(len(p) == 31 for p in b["alignedTemp"])
    size = (352, 149)
    review = Image.new("RGB", (4 * 356, 19 * 172), "#07131d")
    draw = ImageDraw.Draw(review)
    mid = {middle(i) - 1: i for i in range(74)}
    edges = {f - 1 for i in range(74) for f in span(i)}
    # Compare both end pictures and a mid-shot image against the exact
    # compositor output stored in each of the independently encoded segments.
    with av.open(str(film)) as movie, av.open(str(source)) as ref:
        (v,) = movie.streams.video
        assert (v.frames, v.average_rate, v.duration * v.time_base) == (8928, 24, 372)
        assert (v.width, v.height) == (1920, 1080)
        v.codec_context.thread_count = 4
        v.codec_context.thread_type = "AUTO"
        ref.streams.video[0].codec_context.thread_count = 3
        ref.streams.video[0].codec_context.thread_type = "AUTO"
        cue = 0
        lowest = 1
        seen = set()
        changes = []
        max_error = 0
        last = None
        for i, (frame, original) in enumerate(
            zip(movie.decode(video=0), ref.decode(video=0), strict=True)
        ):
            assert (
                frame.pts * frame.time_base == original.pts * original.time_base == Fraction(i, 24)
            )
            y = luma(frame)
            old = luma(original)
            if i >= 24 and i < 8904:
                assert y[136:945:5, ::5].max() > 52, i
            while cue < len(captions) and captions[cue][1] <= i / 24:
                cue += 1
            present = cue < len(captions) and captions[cue][0] <= i / 24
            assert bool(y[970:1050].max() > 85) == bool(old[647:700].max() > 85) == present, (
                i,
                cue,
            )
            if present:
                # Integrate 3x3 and 2x2 luma blocks for a common 640-wide reference.
                one = y[975:1044].astype(float).reshape(23, 3, 640, 3).mean((1, 3))
                two = old[650:696].astype(float).reshape(23, 2, 640, 2).mean((1, 3))
                score = np.corrcoef(one.ravel(), two.ravel())[0, 1]
                assert score > 0.96, (cue, i, score)
                lowest = min(score, lowest)
                seen.add(cue)
            if i in CUTS:
                shot = CUTS.index(i)
                small = {}
                with av.open(
                    str(
                        CACHE
                        / ("full-cuts" if os.getenv("FRAMES") == "full" else "cuts")
                        / f"{shot:02d}.mp4"
                    )
                ) as part:
                    for j, clean in enumerate(part.decode(video=0)):
                        if i + j in edges or i + j in mid:
                            small[i + j] = luma(clean)[::4, ::4].astype(float)
                    assert j + 1 == CUTS[shot + 1] - i
            if i in edges or i in mid:
                err = np.abs(y[::4, ::4] - small[i]).mean()
                max_error = max(max_error, err)
                assert err < 6.0, (i, err)
            if i in mid:
                tile = (
                    frame.to_image()
                    .crop((0, 135, 1920, 945))
                    .resize(size, Image.Resampling.LANCZOS)
                )
                x = 356 * (shot % 4)
                z = 172 * (shot // 4)
                review.paste(tile, (x, z))
                draw.text((x + 4, z + 151), f"{shot:02d}   {TIMELINE[shot][1]}", fill="#d8e6e2")
            if shot in MOVING:
                raw = y[135:945:5, ::5].astype(np.int16)
                if i > CUTS[shot]:
                    changes.append((float(np.abs(raw - last).mean()), i))
                last = raw
        assert i == 8927 and len(seen) == 111
        print("All 8928 frames, 111 cue windows, minimum caption correlation", lowest)
        print("222 shot comparisons, max mean luma difference", max_error)
        print("Largest motion steps", sorted(changes, reverse=True)[:6])
    review.save(CACHE / "all-shots.jpg", quality=94)
    # Check that every requested moving exposure is an independent Cycles image.
    folder = CACHE / os.getenv("FRAMES", "frames")
    count = 0
    for i in MOVING:
        digests = set()
        for f in range(CUTS[i] + 1, CUTS[i + 1] + 1):
            path = folder / f"view-{f:04d}.jpg"
            digest = hashlib.sha256(path.read_bytes()).digest()
            assert digest not in digests, (f, i)
            digests.add(digest)
            count += 1
    print(count, "distinct moving renders across", len(MOVING), "takes")


def stills():
    assets = HERE / "assets"
    assets.mkdir(exist_ok=True)
    times = [6.7, 21.1, 24.7, 39.6, 64.4, 68.3, 130, 228.9, 264.5, 297.6, 310, 336]
    thumbnails = [0, 1, 2, 5, 7, 8, 9, 11]
    saves = {0: "gate", 1: "dryer", 8: "paddles"}
    grid = Image.new("RGB", (3 * 544 - 4, 4 * 232 - 4), "#07131d")
    pairs = Image.new("RGB", (1284, 12 * 276 - 6), "#07131d")
    with av.open(str(film)) as movie, av.open(str(source)) as ref:
        for i, t in enumerate(times):
            n = round(t * 24)

            def at(stream):
                stream.seek(int(n * 1e6 / 24))
                frame = next(f for f in stream.decode(video=0) if round(f.time * 24) >= n)
                assert round(frame.time * 24) == n
                return frame

            frame = at(movie)
            old = at(ref).to_image()
            if i == 0:
                old.save(assets / "poster-old.jpg", quality=95)
                frame.to_image().resize((1280, 720), Image.Resampling.LANCZOS).save(
                    assets / "poster-new.jpg", quality=95
                )
            pic = frame.to_image().crop((0, 135, 1920, 945))
            grid.paste(
                pic.resize((540, 228), Image.Resampling.LANCZOS), (i % 3 * 544, i // 3 * 232)
            )
            pairs.paste(
                old.crop((0, 90, 1280, 630)).resize((640, 270), Image.Resampling.LANCZOS),
                (0, i * 276),
            )
            pairs.paste(pic.resize((640, 270), Image.Resampling.LANCZOS), (644, i * 276))
            if i in saves:
                pic.save(assets / (saves[i] + ".jpg"), quality=96)
            if i in thumbnails:
                pic.resize((384, 162), Image.Resampling.LANCZOS).save(
                    assets / f"shot-{thumbnails.index(i)}.jpg", quality=94
                )
    grid.save(assets / "review.jpg", quality=95)
    pairs.save(CACHE / "side-by-side.jpg", quality=95)


if __name__ == "__main__":
    audit()
    stills()
