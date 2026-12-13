"""Use the English editor, the two real monitor states, and the original mix."""

from pathlib import Path
import json, os, subprocess as sp, shutil, sys
import av, numpy as np
from PIL import Image
from profile_dryer import make_header
from plan import STATES

root = Path(__file__).resolve().parent
film = root.parents[1] / "ten-high"
ref = root.parent / "work/reference/films/ten-high"
work = root / "work"
(work / "assets").mkdir(parents=True, exist_ok=True)
sp.run([sys.executable, root.parent / "handoff.py", "--prepare"], check=True)
mp4 = film / "watch/widescreen.mp4"
shutil.copyfile(mp4, work / "original.mp4")
# Keep the original jaw motion even when the external dialogue is replaced.
with av.open(str(mp4)) as movie:
    assert movie.streams.audio[0].codec_context.sample_rate == 48000
    audio = np.concatenate([f.to_ndarray().mean(axis=0) for f in movie.decode(audio=0)])
rms = np.sqrt(np.mean(audio[: 8928 * 2000].reshape(-1, 2000) ** 2, axis=1))
voice = {who: np.zeros(8928) for who in "ETAM"}
for a, b, who, _ in json.loads((ref / "work/dialogue.json").read_text()):
    k = slice(round(a * 24), round(b * 24))
    line = rms[k]
    amp = np.clip((line - line.min()) / (np.percentile(line, 94) - line.min() + 0.001), 0, 1)
    voice[who][k] = np.convolve(amp, [0.17, 0.66, 0.17], "same")
np.savez_compressed(work / "speech.npz", **voice)
shutil.copyfile(film / "source/screens.cjs", ref / "source/screens.cjs")
sp.run([os.environ.get("NODE", "node"), "source/screens.cjs"], cwd=ref, check=True)
for old, new in (("history", "displays"), ("hold", "waiting")):
    Image.frombytes("RGBA", (3072, 3072), (ref / f"work/{old}.raw").read_bytes()).convert(
        "RGB"
    ).save(work / "assets" / f"{new}.png")
cache = film / "work/cohesive.bin"
if not cache.exists():
    sp.run(
        ["clang++", "-O3", "-mcpu=native", "-std=c++17", film / "source/bed.cpp", "-o", "bed"],
        cwd=work,
        check=True,
    )
    with (work / "cohesive.bin").open("wb") as fd:
        sp.run(["./bed"], cwd=work, stdout=fd, check=True)
else:
    shutil.copyfile(cache, work / "cohesive.bin")
assert (work / "cohesive.bin").stat().st_size == 216 * 10500 * 16
# Seed the revised geometry with the original wet cake. Both solver and
# camera model use profile_dryer.py as the source for blade sections.
make_header(work / "section.h")
sp.run(
    ["clang++", "-O3", "-mcpu=native", "-std=c++17", "-I.", root / "knead.cpp", "-o", "knead"],
    cwd=work,
    check=True,
)
with (work / "paste.bin").open("wb") as positions, (work / "rheology.log").open("w") as log:
    sp.run(["./knead"], cwd=work, stdout=positions, stderr=log, check=True)
assert (work / "paste.bin").stat().st_size == STATES * 10500 * 16
assert (work / "ties.bin").stat().st_size > 0
# Reuse the authored pauses and gaze beats without running the Three.js renderer.
source = (film / "source/motion.cjs").read_text()
section = source[source.index("const pauses=") : source.index("function keyframes(")]
(work / "acting.json").write_bytes(
    sp.check_output(
        [
            os.environ.get("NODE", "node"),
            "-e",
            section + "console.log(JSON.stringify({tracks,pauses}))",
        ]
    )
)

# Calibrate against the exact meshing graph before building the delivery units.
blender = [
    os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender"),
    "-b",
    "--factory-startup",
    "--python-exit-code",
    "1",
]
sp.run(
    [*blender, "--python", "film.py"],
    cwd=root,
    env=dict(os.environ, UNIT="hall", CALIBRATE="1"),
    check=True,
)
sp.run([*blender, "work/hall.blend", "--python", "balance.py"], cwd=root, check=True)
