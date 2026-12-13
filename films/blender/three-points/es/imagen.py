"""Recompose from the cached Cycles takes, keeping the Spanish audio untouched."""

import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from mezcla import CUTS, HERE, ffmpeg, picture

ROOT = HERE.parent
WORK = ROOT / "work"
sys.path.insert(0, str(ROOT))

import finish
import short
from verify import audio


def render(cut, clean, jobs, join_only):
    label, seconds = CUTS[cut]
    portrait = cut == "short"
    count = len(short.vertical if portrait else finish.EDL) - 1
    folder = WORK / "es" / cut / ("clean" if clean else "subtitled")
    folder.mkdir(parents=True, exist_ok=True)
    cues = folder / "cues.json"
    if clean:
        entries = []
    else:
        from subtitulos import read_cues

        entries = [
            [a / 24, b / 24, speaker, lines if portrait else " ".join(lines)]
            for a, b, speaker, lines in read_cues(cut)
        ]
    if join_only:
        if json.loads(cues.read_text(encoding="utf-8")) != entries:
            raise ValueError(
                f"{cut} captions changed. Render again without --join-only."
            )
    else:
        cues.write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")
    os.environ["THREE_POINTS_ES_CUES"] = str(cues)
    os.environ["NODE_PATH"] = str(WORK / "node_modules")
    short.clips = finish.CLIPS = folder
    if not join_only:
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            list(pool.map(short.cut if portrait else finish.edit, range(count)))
    movie = HERE / f"Tres puntos menos - {label}.mp4"
    out = folder / "assembled.mp4"
    finish.assemble(folder, count, movie, out)
    if audio(movie, seconds) != audio(out, seconds):
        raise ValueError(f"{cut} AAC payload, timing or chapters changed")
    picture(out, seconds, "spa")
    if clean:
        video = folder / "imagen.mp4"
        ffmpeg(
            "-i",
            out,
            "-map",
            "0:v:0",
            "-map_chapters",
            "-1",
            "-map_metadata",
            "-1",
            "-an",
            "-c:v",
            "copy",
            "-movflags",
            "+faststart",
            video,
        )
        video.replace(HERE / cut / "imagen.mp4")
    else:
        out.replace(movie)
    print(
        cut,
        "clean" if clean else "subtitled",
        seconds * 24,
        "frames",
        len(entries),
        "cues",
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Produce silent, caption-free pictures for Blender",
    )
    parser.add_argument("--cut", choices=CUTS)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--join-only", action="store_true")
    args = parser.parse_args()
    for cut in [args.cut] if args.cut else ("short", "widescreen"):
        render(cut, args.clean, args.jobs, args.join_only)
