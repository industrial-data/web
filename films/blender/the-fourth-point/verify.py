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
film = HERE / "The Fourth Point - Blender.mp4"
captions = json.loads((REFERENCE / "work/cues.json").read_text())
from revisions import WORDS, revise

original_captions = handoff.captions(ORIGINAL / "captions")
assert len(captions) == 123 and captions == revise(original_captions) == handoff.captions(
    HERE / "soundtrack"
)
assert all(a[1] <= b[0] for a, b in zip(captions, captions[1:]))
for i, (cue, ref) in enumerate(zip(captions, original_captions)):
    assert cue[2] == ref[2]
    if i not in (113, 114, 115, 121):
        assert cue[:2] == ref[:2]
    else:
        assert i in WORDS
assert captions[114][1] <= captions[115][0] < captions[115][1] <= CUTS[95] / 24


def new_bands():
    # Compare the decoded lettering against a fresh uncompressed English typesetting pass.
    import subprocess

    result = {}
    frames = [int(24 * (captions[i][0] + captions[i][1]) / 2) for i in WORDS]
    data = subprocess.check_output(
        [os.environ.get("NODE", "node"), "source/edit.cjs", json.dumps(frames), "render"],
        input=bytes(1536 * 648 * 4 * len(frames)),
        cwd=REFERENCE,
    )
    for cue, pixels in zip(
        WORDS, np.frombuffer(data, "u1").reshape(len(frames), 1080, 1920, 4), strict=True
    ):
        band = pixels[975:1044, :, :3] @ np.array([0.2126, 0.7152, 0.0722])
        result[cue] = band.reshape(23, 3, 640, 3).mean((1, 3))
    return result


def sound(file):
    digest = hashlib.sha256()
    stamps = []
    with av.open(str(file)) as movie:
        (a,) = movie.streams.audio
        assert a.codec_context.sample_rate == 48000 and a.codec_context.channels == 2
        assert a.duration * a.time_base == 392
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
    for k in ("timeline.json", "screens.cjs"):
        assert (REFERENCE / "source" / k).read_bytes() == (ORIGINAL / "source" / k).read_bytes()
    assert (
        hashlib.sha256(source.read_bytes()).hexdigest()
        == "e1e1aa83e8323ef0ea7f6ed44c1a3fd40077ecf91b69bf07a07bcbcf23833f05"
    )
    reference = sound(film)
    original = sound(source)
    assert reference[0] != original[0] and reference[2:] == original[2:]
    assert reference[:2] == sound(CACHE / "mix.m4a")[:2]
    master = CACHE / "The Fourth Point - master.mp4"
    assert sound(master) == reference
    with av.open(str(master)) as movie:
        (v,) = movie.streams.video
        assert (v.frames, v.average_rate, v.duration * v.time_base) == (9408, 24, 392)
        assert (v.width, v.height) == (1920, 1080)
        count = 0
        for p in movie.demux(v):
            if p.size:
                assert p.pts * p.time_base == Fraction(count, 24)
                count += 1
        assert count == 9408
    print(
        "AAC", reference[0], "packets", len(reference[1]), "chapters", len(reference[2]), flush=True
    )
    from experiment import compute, benchmark, DESIGN
    data = json.loads((REFERENCE / "source/results.json").read_text())
    assert data == RESULTS == compute()
    assert data["chosen"] == 1 and data["score"] == 0.93304173
    assert data["candidates"][1][:3] == [0.50, 0.67, 0.75780374]
    assert [round(row[2],2) for row in data["points"]] == [0.63,0.8,0.63]
    study = json.loads((CACHE/"editor/scripts/figure_data/noise-film.json").read_text())
    archive = np.array(study["bayes"]["rows"])
    assert np.allclose(benchmark(archive[:,1:3]),archive[:,4],atol=2e-6,rtol=0)
    assert all(sum(d["bins"])==1000 for d in study["rsm"]["distributions"])
    assert sum(d<0 for d in data["differences"]) == 60
    assert data["noiseWins"] == [517, 60, 1000]
    table = json.loads((HERE / "assets/refits.json").read_text())
    assert np.shape(table["fixed"]) == (16, 4)
    draws = table["illustrativeNoise"]
    assert list(draws) == ["1", "2", "3", "1000"]
    assert np.shape(list(draws.values())) == (4, 16)
    assert np.all(np.diff(list(draws.values()),axis=0)[:,4:9]!=0)
    from experiment import coating, GRID
    grid = np.array(data['fixedScores'])
    assert grid.shape == (9,3) and np.allclose(coating(grid[:,:2]),grid[:,2])
    assert np.allclose(np.array(data['surface']),coating(GRID),rtol=0,atol=5.e-9)
    assert grid[:,2].max()<.65 and np.isclose(coating(data['peak']),1.)
    assert np.allclose(coating(np.array(data['points'])[:,:2]),np.array(data['points'])[:,2])
    assert np.isclose(coating(data['candidates'][1][:2]),data['score'])
    assert len(DESIGN)==12 and len(np.unique(DESIGN,axis=0))==9
    trimmed = np.array(data['reduced'])
    assert len(trimmed)==9 and (trimmed==0).all(axis=1).sum()==1
    assert len(trimmed)-data['budget']==5
    assert 'curvature' in captions[31][3] and 'five short' in captions[32][3]
    import csv
    import soundtrack

    with open(HERE / "soundtrack/dialogue-en.csv") as f:
        rows = list(csv.reader(f))[1:]
    assert len(rows) == 103
    audio = soundtrack.decode(HERE / "soundtrack/dialogue-en.flac")
    for row, (start, stop, key, line) in zip(
        rows, json.load(open(REFERENCE / "work/dialogue.json")), strict=True
    ):
        assert (float(row[1]), float(row[2]), row[-1]) == (start, stop, line)
        assert np.max(abs(audio[round(start * 48000) : round(stop * 48000)])) > 2000
    assert captions[-1][1] < CUTS[100] / 24
    assert not np.any(audio[round(CUTS[100] * 2000) :])
    with open(HERE / "assets/selects.csv") as f:
        frames = list(csv.DictReader(f))
    assert [int(r["blender_frame"]) for r in frames] == [
        f for i in STOCK for f in range(span(i)[0], span(i)[1] + 1)
    ]
    assert all(int(r["source_shot"]) == STOCK[int(r["shot"])] for r in frames)
    assert (
        "Three.js" not in (REFERENCE / "source/edit.cjs").read_text().split("function credits")[1]
    )
    for i in STOCK:
        where = np.array([float(r["source_frame"]) for r in frames if int(r["shot"]) == i])
        step = np.diff(where)
        assert np.all(step > 0.49) and np.all(step < 1.001) and np.ptp(step) < 0.00001
    print("103 spoken lines, pilot data and", len(frames), "continuous source positions verified")
    revised = new_bands()
    cast_changes = []
    joins = []
    previous = None
    size = (352, 149)
    review = Image.new("RGB", (4 * 356, 26 * 172), "#07131d")
    draw = ImageDraw.Draw(review)
    mid = {middle(i) - 1: i for i in range(103)}
    edges = {f - 1 for i in range(103) for f in span(i)}
    # Compare both end pictures and a mid-shot image against the exact
    # compositor output stored in each of the independently encoded segments.
    with av.open(str(film)) as movie, av.open(str(source)) as ref:
        (v,) = movie.streams.video
        assert (v.frames, v.average_rate, v.duration * v.time_base) == (9408, 24, 392)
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
            if i >= 24 and i < 9375:
                assert y[136:945:5, ::5].max() > 52, i
            while cue < len(captions) and captions[cue][1] <= i / 24:
                cue += 1
            present = cue < len(captions) and captions[cue][0] <= i / 24
            # Compare the old caption band to its own clock during the retimed exchange.
            old_present = present
            if captions[113][0] <= i / 24 < captions[116][0] or i / 24 >= captions[121][0]:
                old_present = any(a <= i / 24 < b for a, b, _, _ in original_captions[113:])
            assert bool(old[647:700].max() > 85) == old_present, (i, cue)
            assert bool(y[970:1050].max() > 85) == present, (
                i,
                cue,
            )
            if present:
                # Integrate 3x3 and 2x2 luma blocks for a common 640-wide reference.
                one = y[975:1044].astype(float).reshape(23, 3, 640, 3).mean((1, 3))
                two = old[650:696].astype(float).reshape(23, 2, 640, 2).mean((1, 3))
                if cue in revised:
                    two = revised[cue]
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
            band = y[135:945:4, ::4].astype(np.int16)
            if previous is not None:
                step = float(np.abs(band - previous).mean())
                if shot in STOCK and i > CUTS[shot]:
                    cast_changes.append((step, i))
                if i == CUTS[shot] and EXTEND.get(shot - 1, shot - 1) == EXTEND.get(shot, shot):
                    joins.append((step, i))
            previous = band
            if shot in MOVING:
                raw = y[135:945:5, ::5].astype(np.int16)
                if i > CUTS[shot]:
                    changes.append((float(np.abs(raw - last).mean()), i))
                last = raw
        assert i == 9407 and len(seen) == len(captions)
        print("All 9408 frames, 123 cue windows, minimum caption correlation", lowest)
        print("309 shot comparisons, max mean luma difference", max_error)
        print("Largest motion steps", sorted(changes, reverse=True)[:6])
        print("Smallest archived interframe changes", sorted(cast_changes)[:4])
        print(
            "Within-scene joins", len(joins), "largest luma steps", sorted(joins, reverse=True)[:8]
        )
        assert len(joins) == len(EXTEND)
        assert min(cast_changes)[0] > 0
        with open(CACHE / "joins.csv", "w") as file:
            table = csv.writer(file)
            table.writerow(["time (s)", "output frame", "mean absolute luma change"])
            for step, i in joins:
                table.writerow([round(i / 24, 4), i, round(step, 5)])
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
    times = [1.65, 9.3, 36.1, 100.2, 105.3, 150.25, 158.9, 188.15, 270.2, 299.97, 337.74, 365.3]
    thumbnails = [0, 3, 4, 5, 7, 8, 10, 11]
    saves = {
        0: "key",
        3: "two-factor",
        4: "budget",
        5: "three-samples",
        7: "network",
        8: "signature",
        9: "controls",
        10: "handover",
        11: "river",
    }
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
