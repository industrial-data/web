"""Plan the English sequels from tracked sources. Never modify the site or original films."""

import argparse
import csv
import hashlib
import io
import json
from math import floor
import os
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FPS = 24
CAST = {"Elena": "E", "Tom": "T", "Maya": "A", "Ruth": "M", "Leo": "L"}
# English edit at baeb05b. Treat a replacement movie as a deliberate re-conform.
FILMS = {
    "ten-high": (
        74,
        8928,
        111,
        "data.json",
        "b4edf663d191fb95973dd6ced27806b6ceeaa438959ce05e9287d43840679856",
    ),
    "the-fourth-point": (
        103,
        9408,
        122,
        "results.json",
        "e1e1aa83e8323ef0ea7f6ed44c1a3fd40077ecf91b69bf07a07bcbcf23833f05",
    ),
}


def frame(seconds):
    # Match the original JS compositor's Math.round and both encode.py files.
    return floor(seconds * FPS + 0.5)


def seconds(stamp):
    h, m, s = stamp.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s.replace(",", "."))


def captions(folder):
    (source,) = folder.glob("*.en.srt")
    cues = []
    for block in source.read_text(encoding="utf-8-sig").strip().split("\n\n"):
        index, timing, line = block.split("\n", 2)
        start, stop = map(seconds, timing.split(" --> "))
        name, text = line.split(": ", 1)
        if int(index) != len(cues) + 1 or stop <= start:
            raise ValueError(f"Bad cue {index} in {source}")
        cues.append([round(start, 3), round(stop, 3), CAST[name], text])
    return cues


def sheet(cuts, dialogue, cues):
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow(
        [
            "shot",
            "take",
            "overlay",
            "edit_in_0",
            "edit_out_exclusive_0",
            "blender_first_1",
            "blender_last_1",
            "frames",
            "take_offset_frames",
            "speakers",
            "caption_ids_1",
        ]
    )
    for i, (row, after) in enumerate(zip(cuts, cuts[1:])):
        start, stop = frame(row[0]), frame(after[0])
        if stop <= start:
            raise ValueError(f"Empty shot {i}")
        offset = frame(row[3]) if len(row) > 3 else 0
        voices = dict.fromkeys(k for a, b, k, *_ in dialogue if a * FPS < stop and b * FPS > start)
        ids = [
            str(n)
            for n, (a, b, *_) in enumerate(cues, 1)
            if a * FPS <= stop - 1 and b * FPS > start
        ]
        table.writerow(
            [
                i,
                row[1],
                row[2],
                start,
                stop,
                start + 1,
                stop,
                stop - start,
                offset,
                " ".join(voices),
                " ".join(ids),
            ]
        )
    return out.getvalue()


def prepare(slug, base, data, cues, dialogue):
    # Mirror only the paths required by the original full-resolution CLI editor.
    # Do not call either site's build.sh or write to an original work directory.
    stage = HERE / "work" / "reference"
    folder = stage / "films" / slug
    work = folder / "work"
    (folder / "source").mkdir(parents=True, exist_ok=True)
    (work / "review").mkdir(parents=True, exist_ok=True)
    for name in ("edit.cjs", "timeline.json", data):
        shutil.copyfile(base / "source" / name, folder / "source" / name)
    shutil.copyfile(REPO / "films/three-points/source/es/fonts.cjs", work / "fonts.cjs")
    if slug == "the-fourth-point":
        rel = Path("scripts/figure_data/noise-film.json")
        (stage / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / rel, stage / rel)
    for filename, rows in [("cues.json", cues), ("dialogue.json", dialogue)]:
        (work / filename).write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return folder


def proof(folder, cuts):
    """Run the original compositor at every shot midpoint with a neutral background."""
    frames = [(frame(a[0]) + frame(b[0]) - 1) // 2 for a, b in zip(cuts, cuts[1:])]
    pixel_buffer = bytes((15, 18, 24, 255)) * (1536 * 648)
    env = dict(os.environ)
    env.setdefault("NODE_PATH", str(HERE / "three-points/work/node_modules"))
    cmd = [env.get("NODE", "node"), "source/edit.cjs", json.dumps(frames), "stills"]
    with subprocess.Popen(cmd, cwd=folder, stdin=subprocess.PIPE, env=env) as editor:
        for _ in frames:
            editor.stdin.write(pixel_buffer)
        editor.stdin.close()
        if editor.wait():
            raise RuntimeError(f"Original editor failed in {folder}")
    for i in frames:
        image = folder / f"work/review/f{i}.jpg"
        if not image.is_file() or image.stat().st_size == 0:
            raise RuntimeError(f"Missing proof {image}")
    print(f"Rendered {len(frames)} overlay proofs in {folder}/work/review")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate tracked CSV plans")
    parser.add_argument(
        "--prepare", action="store_true", help="Stage editor inputs in ignored work/reference"
    )
    parser.add_argument(
        "--proof", action="store_true", help="Also test every shot's English overlay using Node"
    )
    args = parser.parse_args()
    speech = json.loads((REPO / "scripts/i18n/timeline.json").read_text(encoding="utf-8"))
    for slug, (shots, total, count, data, digest) in FILMS.items():
        base = REPO / "films" / slug
        cuts = json.loads((base / "source/timeline.json").read_text(encoding="utf-8"))
        # These immutable clock references predate the revised Film III dialogue.
        # Extract just the necessary files from Git into the ignored edit cache.
        ref = HERE / "work/reference/films" / slug
        srt = next((base / "captions").glob("*.en.srt"))
        for rel in (Path("captions") / srt.name, Path("watch/widescreen.mp4")):
            dest = ref / rel
            if dest.exists() and dest.suffix == ".mp4" and hashlib.sha256(dest.read_bytes()).hexdigest() == digest:
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            revision = "baeb05be1b9c1ddd86481ff1c8d4fd7aaebbda3f91495f0dd711370d12b44ed6"
            dest.write_bytes(subprocess.check_output(
                ["git", "-C", REPO, "show", f"{revision}:films/{slug}/{rel}"]
            ))
        cues = captions(ref / "captions")
        with (ref / "watch/widescreen.mp4").open("rb") as file:
            signature = hashlib.sha256()
            for block in iter(lambda: file.read(1024 * 1024), b""):
                signature.update(block)
            if signature.hexdigest() != digest:
                raise ValueError(f"Check the English picture and audio lock for {slug}")
        if (len(cuts) - 1, frame(cuts[0][0]), frame(cuts[-1][0]), len(cues)) != (
            shots,
            0,
            total,
            count,
        ):
            raise ValueError(f"Review timing changes for {slug}")
        plan = HERE / "plans" / f"{slug}.csv"
        lines = sheet(cuts, speech[slug], cues)
        if args.write:
            plan.parent.mkdir(exist_ok=True)
            plan.write_text(lines, encoding="utf-8")
        elif plan.read_text(encoding="utf-8") != lines:
            raise ValueError(f"Plan out of date for {slug}. Review and rerun with --write")
        if args.prepare or args.proof:
            folder = prepare(slug, base, data, cues, speech[slug])
            if args.proof:
                proof(folder, cuts)
        print(
            f"{slug} · {shots} shots · {total} frames · {len(speech[slug])} lines · {count} captions"
        )


if __name__ == "__main__":
    main()
