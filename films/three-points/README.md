# Three Points

Elena and Tom have until Friday to recover three points of distillation yield. On Monday, Tom’s daughter is supposed to start her apprenticeship at the plant.

| Final edit | Duration | Master at 24 fps | Compact MP4 | English captions | Voice script |
| --- | ---: | --- | --- | --- | --- |
| Widescreen | 4:40 | 1920 × 1080 | [Preview](watch/widescreen.mp4) | [SRT](captions/Three-Points-3D.en.srt) | [Script](captions/Recording-script.txt) |
| YouTube Short with paper credits | 1:57 | 1080 × 1920 | [Preview](watch/short.mp4) | [SRT](captions/Three-Points-Short-Credits.en.srt) | [Script](captions/Short-recording-script.txt) |

The previews are small review copies. Use the original stereo masters for distribution. The Short includes the final line from the widescreen film and both research references.

## Get the original files

Git and Python 3.10+ are enough to restore the finished files. Run the first two commands only for a new checkout.

```sh
git clone --depth 1 --branch main https://github.com/industrial-data/web.git
cd web/films/three-points
python3 restore.py all
```

Files appear in `originals/`. Running `python3 restore.py` without arguments restores just the two master MP4s. Choose specific files with commands such as `python3 restore.py short short-dialogue short-score-effects`.

The [media branch](https://github.com/industrial-data/web/tree/three-points-media/archive/three-points) keeps the large originals separate from the website. Each file is stored as numbered binary parts. The script reads the commit pinned in [manifest.json](manifest.json), verifies the SHA-256 of every part and finished file, and refuses to overwrite a modified copy. It can reuse a local Git checkout containing that commit. Otherwise the first run downloads the media branch into `.cache/media` even for one item. Allow roughly 1 GB of free space for the cache and restored files together. No Git LFS setup is needed.

For offline use, keep this folder together with the unpacked media branch. Run `python3 restore.py all --from-dir /path/to/branch-root` where the branch root contains `archive/three-points/`. For a backup on a different drive, add `--output /path/to/backup`.

| Restore key | Original | Use |
| --- | --- | --- |
| `wide` | `Three-Points-3D.mp4` | Finished widescreen master with three chapters |
| `short` | `Three-Points-Short-Credits.mp4` | Finished vertical master |
| `dialogue`, `score-effects` | `dialogue.flac`, `score-effects.flac` | Widescreen stereo stems at 48 kHz |
| `short-dialogue`, `short-score-effects` | `short-dialogue.flac`, `short-score-effects.flac` | Vertical stereo stems at 48 kHz |
| `takes` | `takes.zip` | 93 individual WAV recordings used by the two production timelines |
| `scenes` | `scenes.zip` | Four static GLB scenes for Blender or a glTF viewer |

**To dub a film**, mute its MP4 audio, place the corresponding score and effects track at 00:00 and record the replacement dialogue against the script. The original dialogue stem includes the radio treatment. The final mix applies nonlinear saturation, so adding the stems can give slightly different peaks. Both films have visible captions. For a translated picture edit, update the caption text in the source and render again.

## Rebuild or change the films

The production pipeline uses Three.js to generate the plant, control room and characters. Python and GLSL render the animated cameras and lighting. The Node editors add full-resolution graphics and captions. FFmpeg encodes the final films. These tools run independently of the website.

The reference environment used Linux, Bash, Node.js 24 with npm, Python 3.12, FFmpeg 7.1 with libx264 and ffprobe, and OpenGL 3.3 via EGL. Mesa software rendering works. Allow several GB of temporary storage and time for thousands of frames. Install Inter, Space Grotesk, DM Mono and DejaVu Sans for the main lettering. The source also names Barlow Condensed, Caveat and Cormorant Garamond. Fonts, graphics drivers and encoder versions can affect output. Use `restore.py` when you need the exact original bytes.

From this directory, prepare a virtual environment and try one shot of each format first.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash build.sh check
```

The build installs the locked npm dependencies in `work/` and restores the original takes automatically. The check creates both full mixes, captions, four GLBs, two camera clips and two finished frames in `work/review/18.jpg` and `work/vertical/still/60.jpg`.

| Command | Result |
| --- | --- |
| `bash build.sh all` | Both master renders plus captions in `work/out/` and `work/vertical/out/` |
| `bash build.sh wide` or `bash build.sh short` | One picture edit. Both mixes are built because the Short reuses the last line from the film. |
| `bash build.sh audio` | `work/mix.wav`, `work/vertical/final-mix.wav`, stems, captions and recording text |
| `bash build.sh scenes` | Static model exports under `work/scenes/` |
| `bash build.sh edit` | Both edits using previously rendered camera clips. Run a full build first. |
| `bash previews.sh` | Small review copies of the original masters under `work/previews/` |

Change files in [source](source) and keep generated work separate. Each invocation refreshes source files inside `work/`. For a clean build move `work/` aside first. To review individual moments after a full render, run the following from the project directory.

```sh
(cd work && node edit.cjs frames 18 77 161 269)
(cd work/vertical && node edit.cjs frames 60 99 111)
```

### Where to edit

| Change | Files under `source/` |
| --- | --- |
| Equipment, people, materials and screens | `set.cjs`, `female.json`, `male.json`, `vertical/display.cjs` |
| Cameras, timing and lighting | `shots.py`, `shoot.py` and the corresponding files in `vertical/` |
| Cuts, charts, typography and end credits | `timeline.json`, `edit.cjs`, `graph/`, `vertical/cuts.json`, `vertical/edit.cjs` |
| Widescreen dialogue and music | `story.txt`, `voice.py`, `lock.json`, `dialog.json`, `cues.json`, `mix.py` |
| Short dialogue, score, closing line and captions | `vertical/script.txt`, `talk.py`, `dialog.json`, `score.py`, `coda.py`, `cc.txt`, `cc.py` in the same folder |
| Scene export and final encoding | `glb.py`, `master.sh`, `vertical/finish.sh` |

The Short's script is the input to the first mix. Numeric rows reuse zero-based lines from the widescreen dialogue. The last line of that first mix is a guide. [coda.py](source/vertical/coda.py) takes the approved line from the widescreen dialogue at 266.776 s and inserts it at 97.415 s. Its music continues over the paper credits. For a new ending, adjust that handoff, the last cue in `vertical/cc.txt` and its timing in `vertical/cc.py`. The [Short recording script](captions/Short-recording-script.txt) reflects the final performance.

### Generate new voice lines

Normal renders use the archived takes. Only new synthesized speech needs eSpeak NG and the two external [Kokoro ONNX v1.0 files](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0). Put them in a separate folder. To test changed dialogue, then render with the new performance, use

```sh
python3 -m pip install -r voice-requirements.txt
export KOKORO_DIR=/absolute/path/to/model-folder
bash build.sh voices
REVOICE=1 bash build.sh all
```

Unchanged lines use cached WAVs. To resynthesize a particular take with a different voice blend, move its WAV out of `work/takes/` or `work/vertical/takes/` after the initial build. Check the original timing lock, the Short's line breaks and both edit lists for overlaps. Changes to `work/` stay local, so keep any new takes you want to reuse.

| Model file | SHA-256 used for these films |
| --- | --- |
| `kokoro-v1.0.onnx` | `7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5` |
| `voices-v1.0.bin` | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` |

## Research and credits

The plant, people and trial are fictional. The workbook uses a constructed yield. See [engineering notes](research/Research-notes.txt) for assumptions, data attribution and model limitations. To repeat the numerical checks, run

```sh
python3 -m pip install -r research/requirements.txt
python3 research/check_case.py research/distillation_tower_noise_paper.xlsx
```

The film draws on [Mowbray et al. (2022)](https://doi.org/10.1039/D1RE00541C) and [Vallerio, del Rio Chanona and Navarro-Brull (2026)](https://doi.org/10.1016/j.dche.2026.100290). Character meshes derive from the [MakeHuman](https://github.com/makehumancommunity/makehuman) CC0 base and targets. The scenes use [Three.js](https://threejs.org/). The score, ambience and effects are generated by the included scripts. See the [site credits](../../credits.html) for research material attribution.
