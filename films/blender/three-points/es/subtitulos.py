"""Read the same timed Spanish captions for Blender and the delivery encoder."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def frame(stamp):
    h, m, seconds = stamp.replace(",", ".").split(":")
    return round((int(h) * 3600 + int(m) * 60 + float(seconds)) * 24)


def read_cues(cut):
    """Match complete subtitles to script lines, retaining the original speaker."""
    folder = HERE / cut
    with (folder / "guion.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    text = (folder / "subtitulos.es.srt").read_text(encoding="utf-8-sig")
    previous = index = 0
    spoken = ""
    for number, block in enumerate(text.strip().split("\n\n"), 1):
        label, clock, *lines = block.splitlines()
        start, end = map(frame, clock.split(" --> "))
        if (
            int(label) != number
            or not previous <= start < end
            or not 1 <= len(lines) <= 2
        ):
            raise ValueError(f"{cut} subtitle {number} has invalid timing or layout")
        row = rows[index]
        spoken = " ".join([spoken, *lines]).strip()
        if not row["Texto"].startswith(spoken):
            raise ValueError(f"{cut} subtitle {number} differs from take {index + 1}")
        yield start, end, row["ID"], lines
        if spoken == row["Texto"]:
            spoken = ""
            index += 1
        previous = end
    if index != len(rows):
        raise ValueError(f"{cut} has captions for {index} of {len(rows)} takes")
