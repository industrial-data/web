"""Build the two vertical sequels from the clean East Quay takes and dubbing kit."""

import argparse
import csv
import hashlib
import subprocess as sp

import av
import numpy as np
from dialogue import cues
from mix import CODES, RATE, read
from prepare import FF, FILMS, HOME, LANGS, MEDIA, ff, signature
from verify import subtitles

# In and exclusive out, on the full films' 24 fps clocks. Last insert is silent
# except for music and location sound. Do not copy dialogue from the epilogue.
EDITS = {
    2: [
        (466, 665),
        (779, 1090),
        (1482, 1886),
        (3485, 3621),
        (4269, 5774),
        (6195, 6315),
        (6553, 6864),
        (7598, 7684),
    ],
    3: [
        (845, 1170),
        (1315, 1494),
        (1706, 1816),
        (2569, 2988),
        (3199, 4122),
        (6535, 7820),
        (8729, 8824),
    ],
}
SLUG = {2: "ten-high", 3: "the-fourth-point"}
SPF = RATE // 24
LENGTH = {i: sum(b - a for a, b in ed) // 24 for i, ed in EDITS.items()}
assert all(sum(b - a for a, b in ed) == LENGTH[i] * 24 for i, ed in EDITS.items())


def paths(i):
    name = SLUG[i] + "-short"
    key = f"0{i + 3}-{name}"
    return (MEDIA / key, HOME / "films" / key, MEDIA / "upload" / (key + ".mp4"))


def stamp(seconds):
    m, ms = divmod(round(seconds * 1000), 60000)
    return f"00:{m:02}:{ms // 1000:02},{ms % 1000:03}"


def captions(i, lang):
    src = f"0{i}-{SLUG[i]}"
    folder = paths(i)[1]
    folder.mkdir(exist_ok=True, parents=True)
    file = folder / f"{SLUG[i]}-short.{lang}.srt"
    blocks = []
    offset = 0
    rows = list(cues(src, lang))
    for a, b in EDITS[i][:-1]:
        for start, end, line in rows:
            if a <= (start + end) * 12 < b:
                assert a / 24 - start < 0.25 and end - b / 24 < 0.25, (lang, start, end)
                lo = (offset - a) / 24 + max(start, a / 24)
                hi = (offset - a) / 24 + min(end, b / 24)
                blocks.append(f"{len(blocks) + 1}\n{stamp(lo)} --> {stamp(hi)}\n{line}")
        offset += b - a
    file.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    return subtitles(file, LENGTH[i])


def fade(x, head, tail):
    if head:
        x[:head] *= np.linspace(0, 1, head)[:, None]
    if tail:
        x[-tail:] *= np.linspace(1, 0, tail)[:, None]
    return x


def background(i):
    stems = FILMS / "blender" / SLUG[i] / "soundtrack"
    size = LENGTH[i] * RATE
    bed = np.zeros((size, 2), np.float32)
    for name in ("effects", "scene-effects", "suspense", "music"):
        original = read(stems / (name + ".flac"), 2)
        off = 0
        for j, (a, b) in enumerate(EDITS[i]):
            count = (b - a) * SPF
            # Interleave the outgoing and incoming score handles at each splice.
            # Keep all foley transients locked to the actual frame.
            if name == "music":
                handle = RATE // 2
                left = handle if off else 0
                right = handle if off + count < size else 0
                piece = original[a * SPF - left : b * SPF + right].copy()
                bed[off - left : off + count + right] += fade(piece, 2 * left, 2 * right)
            else:
                piece = original[a * SPF : b * SPF].copy()
                bed[off : off + count] += fade(piece, 1440, 1920)
            off += count
    return fade(bed, 2400, 48000)


def dialogue(i, lang):
    slug = SLUG[i]
    if lang == "en":
        folder = FILMS / "blender" / slug / "soundtrack"
        track = folder / "dialogue-en.flac"
        with track.with_suffix(".csv").open() as f:
            windows = [
                (round(float(r[1]) * RATE), round(float(r[2]) * RATE))
                for r in list(csv.reader(f))[1:]
            ]
    else:
        track = MEDIA / f"0{i}-{slug}" / f"{slug}.{lang}.flac"
        with track.with_suffix(".csv").open() as f:
            windows = [(int(r[0]), int(r[1])) for r in list(csv.reader(f))[1:]]
    src = read(track, 2)
    out = np.zeros((LENGTH[i] * RATE, 2), np.float32)
    off = 0
    for a, b in EDITS[i][:-1]:
        a *= SPF
        b *= SPF
        keep = [(x, y) for x, y in windows if a <= (x + y) / 2 < b]
        # Include every take in full. At some splices a dub starts earlier or
        # ends later than the corresponding English utterance.
        x0, y1 = keep[0][0], keep[-1][1]
        assert a - x0 < RATE * 0.25 and y1 - b < RATE * 0.25, (lang, a, b, x0, y1)
        before = max((y for x, y in windows if y <= x0), default=0)
        after = min((x for x, y in windows if x >= y1), default=len(src))
        lo = max(before, min(a, x0))
        hi = min(after, max(b, y1))
        dst = off + lo - a
        assert dst >= 0 and not out[dst : dst + hi - lo].any(), (lang, dst, lo, hi)
        out[dst : dst + hi - lo] = fade(src[lo:hi].copy(), 240, 240)
        off += b - a
    return out


def tracks(i):
    folder = paths(i)[0]
    folder.mkdir(exist_ok=True, parents=True)
    bed = background(i)
    for lang in ["en", *LANGS]:
        n = captions(i, lang)
        voice = dialogue(i, lang)
        sound = voice + bed
        peak = np.abs(sound).max()
        assert np.isfinite(peak) and peak > 0.1
        sound *= min(1.12, 0.89 / peak)
        path = folder / f"{SLUG[i]}-short.{lang}.m4a"
        sp.run(
            [
                FF,
                "-v",
                "error",
                "-nostdin",
                "-y",
                "-f",
                "f32le",
                "-ar",
                str(RATE),
                "-ac",
                "2",
                "-i",
                "-",
                "-c:a",
                "aac",
                "-b:a",
                "224k",
                "-metadata:s:a:0",
                "language=" + ("eng" if lang == "en" else CODES[lang]),
                "-movflags",
                "+faststart",
                path,
            ],
            input=sound.tobytes(),
            check=True,
        )
        signature(path, LENGTH[i])
        print(path.name, LENGTH[i], n, "cues, peak", round(float(abs(sound).max()), 3), flush=True)


def dubbed_uploads(i):
    """Make single-language MP4s using stream copy and check the payloads."""
    folder, _, master = paths(i)
    dest = MEDIA / "dubbed-shorts"
    dest.mkdir(exist_ok=True)

    def picture(file):
        digest = hashlib.sha256()
        with av.open(str(file)) as clip:
            (v,) = clip.streams.video
            assert v.frames == LENGTH[i] * 24
            for packet in clip.demux(v):
                digest.update(bytes(packet))
        return digest.digest()

    original = picture(master)
    for lang in LANGS:
        audio = folder / f"{SLUG[i]}-short.{lang}.m4a"
        out = dest / f"{master.stem}.{lang}.mp4"
        ff(
            "-i",
            master,
            "-i",
            audio,
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            out,
        )
        assert picture(out) == original
        assert signature(out, LENGTH[i]) == signature(audio, LENGTH[i])
        print(out.name, "verified", flush=True)


def bundle(i):
    """Local review version with one picture and nine selectable track pairs."""
    folder, subs, video = paths(i)
    name = SLUG[i] + "-short"
    languages = ["en", *LANGS]
    labels = [
        "English",
        "Español",
        "Français",
        "Italiano",
        "Português (Brasil)",
        "日本語",
        "中文（简体）",
        "हिन्दी",
        "Deutsch",
    ]
    args = ["-i", video]
    for lang in LANGS:
        args += ["-i", folder / f"{name}.{lang}.m4a"]
    for lang in languages:
        args += ["-i", subs / f"{name}.{lang}.srt"]
    args += ["-map", "0:v"]
    for j in range(len(languages)):
        args += ["-map", f"{j}:a"]
    for j in range(len(languages)):
        args += ["-map", f"{j + len(languages)}:s"]
    for j, (lang, label) in enumerate(zip(languages, labels, strict=True)):
        for kind in ("a", "s"):
            key = f"{kind}:{j}"
            args += [
                "-metadata:s:" + key,
                "language=" + ("eng" if j == 0 else CODES[lang]),
                "-metadata:s:" + key,
                "handler_name=" + label,
                "-disposition:" + key,
                "default" if j == 0 and kind == "a" else "0",
            ]
    out = folder / f"{name}.multilingual.mp4"
    ff(*args, "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text", "-movflags", "+faststart", out)
    with av.open(str(out)) as clip:
        assert len(clip.streams.video) == 1
        expected = ["eng"] + [CODES[lang] for lang in LANGS]
        for streams in (clip.streams.audio, clip.streams.subtitles):
            assert [s.metadata["language"] for s in streams] == expected
        assert all(s.duration * s.time_base == LENGTH[i] for s in clip.streams.audio)
        assert clip.streams.video[0].frames == LENGTH[i] * 24
        counts = [0] * len(languages)
        for packet in clip.demux(*clip.streams.subtitles):
            if packet.size > 2:
                counts[packet.stream.index - 10] += 1
        assert counts == [subtitles(subs / f"{name}.{lang}.srt", LENGTH[i]) for lang in languages]
    print(out, "nine audio tracks and nine subtitle tracks", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("step", choices=["audio", "proof", "video", "verify", "bundle", "dubs"])
    p.add_argument("films", type=int, nargs="*", default=[2, 3])
    args = p.parse_args()
    for i in args.films:
        if args.step == "audio":
            tracks(i)
        elif args.step == "bundle":
            bundle(i)
        elif args.step == "dubs":
            dubbed_uploads(i)
        else:
            from portrait_edit import render, verify

            if args.step == "verify":
                verify(i)
            else:
                render(i, args.step == "proof")
