"""Private copy of the film's editor. Only this copy receives revised credits and labels."""

from experiment import write
write()
from plan import *
import shutil, os, subprocess as sp
from PIL import Image

(HERE / "assets").mkdir(exist_ok=True)
for d in [
    REFERENCE / "source",
    REFERENCE / "work",
    CACHE / "editor/scripts/figure_data",
    CACHE / "frames",
    CACHE / "audio",
]:
    d.mkdir(exist_ok=True, parents=True)
import sys
sp.run([sys.executable, HERE.parent / "handoff.py", "--prepare"], check=True)
shutil.copy(HERE.parent / "work/reference/films/the-fourth-point/watch/widescreen.mp4", CACHE / "original.mp4")
for n in ["screens.cjs", "edit.cjs", "timeline.json"]:
    shutil.copy(ORIGINAL / "source" / n, REFERENCE / "source" / n)
shutil.copy(HERE / "assets/pilot.json", REFERENCE / "source/results.json")
shutil.copy(
    ORIGINAL.resolve().parents[1] / "scripts/figure_data/noise-film.json",
    CACHE / "editor/scripts/figure_data",
)
for n in ["fonts.cjs", "dialogue.json", "cues.json"]:
    shutil.copy(
        HERE.parent / "work/reference/films/the-fourth-point/work" / n, REFERENCE / "work" / n
    )
from revisions import stage_editor

stage_editor()
sp.run([os.environ.get("NODE", "node"), "source/screens.cjs"], cwd=REFERENCE, check=True)
for name in ["early", "plans", "tests", "last", "done"]:
    im = Image.frombytes(
        "RGBA", (3072, 3072), (REFERENCE / f"work/{name}.raw").read_bytes()
    ).convert("RGB")
    im.save(HERE / f"assets/{name}.png")
shutil.copy(REFERENCE / "work/dialogue.json", CACHE / "audio")
