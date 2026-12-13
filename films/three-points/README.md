# Three Points

East Quay I · 4:40 film · 1:57 Short · 24 fps

Elena and Tom have until Friday to recover three points of distillation yield. On Monday, Tom’s daughter is supposed to start her apprenticeship at the plant.

The [five original storyboards](art/), [image prompts](art/prompts.md#original-image-prompts) and [ChatGPT film brief](art/prompts.md#original-chatgpt-film-brief) document the first cinematic cut. The 3D film and Short build independently of the artwork.

## English original and localizations

| Language | Watch film | Film files | Short · 1:57 |
| --- | --- | --- | --- |
| **English (original)** | [Three Points](https://industrialdata.org/films/three-points/) | [MP4](watch/widescreen.mp4) · [Transcript](captions/Recording-script.txt) · [SRT](captions/Three-Points-3D.en.srt) | [MP4](watch/short.mp4) · [Transcript](captions/Short-recording-script.txt) · [SRT](captions/Three-Points-Short-Credits.en.srt) |
| Español | [Tres puntos menos](https://industrialdata.org/es/films/three-points/) | [MP4](watch/widescreen-es.mp4) · [Transcript](captions/Guion-es.txt) · [SRT](captions/Tres-puntos-menos.es.srt) | [MP4](watch/short-es.mp4) · [Transcript](captions/Guion-Short-es.txt) · [SRT](captions/Tres-puntos-menos-Short.es.srt) |
| Français | [Trois points](https://industrialdata.org/fr/films/three-points/) | [MP4](watch/widescreen-fr.mp4) · [Transcript](captions/widescreen-fr.txt) · [WebVTT](captions/widescreen-fr.vtt) | [MP4](watch/short-fr.mp4) · [Transcript](captions/short-fr.txt) · [WebVTT](captions/short-fr.vtt) |
| Italiano | [Tre punti](https://industrialdata.org/it/films/three-points/) | [MP4](watch/widescreen-it.mp4) · [Transcript](captions/widescreen-it.txt) · [WebVTT](captions/widescreen-it.vtt) | [MP4](watch/short-it.mp4) · [Transcript](captions/short-it.txt) · [WebVTT](captions/short-it.vtt) |
| Português (Brasil) | [Três pontos](https://industrialdata.org/pt-br/films/three-points/) | [MP4](watch/widescreen-pt-br.mp4) · [Transcript](captions/widescreen-pt-br.txt) · [WebVTT](captions/widescreen-pt-br.vtt) | [MP4](watch/short-pt-br.mp4) · [Transcript](captions/short-pt-br.txt) · [WebVTT](captions/short-pt-br.vtt) |
| 日本語 | [３ポイント](https://industrialdata.org/ja/films/three-points/) | [MP4](watch/widescreen-ja.mp4) · [Transcript](captions/widescreen-ja.txt) · [WebVTT](captions/widescreen-ja.vtt) | [MP4](watch/short-ja.mp4) · [Transcript](captions/short-ja.txt) · [WebVTT](captions/short-ja.vtt) |
| 简体中文 | [三个百分点](https://industrialdata.org/zh/films/three-points/) | [MP4](watch/widescreen-zh.mp4) · [Transcript](captions/widescreen-zh.txt) · [WebVTT](captions/widescreen-zh.vtt) | [MP4](watch/short-zh.mp4) · [Transcript](captions/short-zh.txt) · [WebVTT](captions/short-zh.vtt) |
| हिन्दी | [तीन अंक](https://industrialdata.org/hi/films/three-points/) | [MP4](watch/widescreen-hi.mp4) · [Transcript](captions/widescreen-hi.txt) · [WebVTT](captions/widescreen-hi.vtt) | [MP4](watch/short-hi.mp4) · [Transcript](captions/short-hi.txt) · [WebVTT](captions/short-hi.vtt) |

The original English masters are 1920 × 1080 for the film and 1080 × 1920 for the Short. The Short includes the research references in its closing credits. For distribution, use the current stereo masters at `work/out/Three-Points-3D.mp4` and `work/vertical/out/Three-Points-Short-Credits.mp4`.

## English soundtrack and dubbing

The English film and Short use ElevenLabs v4 for dialogue. Eleven Music v2 supplied one instrumental score. The Short uses a separate edit of that score and reuses 14 spoken lines from the film. The seven existing dubs retain their previous audio.

| Character | Voice | ElevenLabs voice ID |
| --- | --- | --- |
| Elena Marín | Sarah | `EXAVITQu4vr4xnSDxMaL` |
| Tom Ellis | Roger | `CwhRBWXzGAHq8TQ4Fs17` |
| Ruth Shaw | Alice | `Xb7hH8MSUJpSbSDYk0k2` |

| Edit | 1 · English voices | 2 · Score | 3 · Plant and radio | 4 · Scene effects | 5 · Suspense |
| --- | --- | --- | --- | --- | --- |
| 4:40 film | [Dialogue](soundtrack/widescreen/dialogue-en.flac) | [Music](soundtrack/widescreen/music.flac) | [Ambience](soundtrack/widescreen/effects.flac) | [Scene effects](soundtrack/widescreen/scene-effects.flac) | [Wait](soundtrack/widescreen/wait.flac) |
| 1:57 Short | [Dialogue](soundtrack/short/dialogue-en.flac) | [Music](soundtrack/short/music.flac) | [Ambience](soundtrack/short/effects.flac) | [Scene effects](soundtrack/short/scene-effects.flac) | [Wait](soundtrack/short/wait.flac) |

All five FLAC tracks for each edit start at picture zero and run to the final frame in 48 kHz stereo. Dialogue includes the radio filtering and room reflections. Track 3 holds the original equipment sounds, radio clicks and plant ambience. Track 4 adds the door latch in the film, plus typing, liquid bubbling, pressure releases and waterfront sounds in both edits.

Track 5 is a single falling bass hit just after Elena says “Wait.” A layer of sub-bass descends from 57 to 32 Hz and fades under her next line. The hit starts at 02:32.706 and lasts 3.8 seconds in the film. In the Short it starts at 00:51.202 and lasts 2.65 seconds. For a dub, time the end of the translated word to the hit. You can move or mute this track independently of the music and scene effects.

Run `python3 soundtrack.py` from this folder with NumPy and FFmpeg to build both English mixes without calling ElevenLabs. The voice-free mixes of tracks 2–5 are `work/score-effects.wav` and `work/vertical/final-score-effects.wav`. Each adds to its matching dialogue track at unity gain. The [Blender project](../blender/three-points/Three%20Points.blend) also packs the five widescreen stems on separate channels.

For a new dub, record only the translated dialogue. Match the localized caption times and supply a full-length, level-matched WAV or FLAC including silence over the credits. For example, to audition a French performance against the existing French picture, run

```sh
python3 soundtrack.py --cut widescreen --language fr --dialogue /path/to/film-fr.flac
python3 soundtrack.py --cut short --language fr --dialogue /path/to/short-fr.flac
```

The [mixer](soundtrack.py) checks duration and peak levels, sums the new voices with the shared music and effects, and copies the localized video stream. Review the WAV and MP4 in `work/dubs/fr/`. Files in `watch/` stay untouched. Substitute the corresponding site language code for other editions. The English dialogue stems can be used to test the workflow with `--language en`.

## Get the original English files

The media archive preserves the original English release, which predates the new titles and closing dialogue. Use the [English build](#rebuild-or-change-the-english-films) for updated masters. Git and Python 3.10+ can restore the archival files. Run the first two commands only for a new checkout.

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

## Rebuild or change the English films

The production pipeline uses Three.js to generate the plant, control room and characters. Python and GLSL render the animated cameras and lighting. The Node editors add full-resolution graphics and captions. FFmpeg encodes the final films. These tools run independently of the website.

The reference environment used Linux, Bash, Node.js 24 with npm, Python 3.12, FFmpeg 7.1 with libx264 and ffprobe, and OpenGL 3.3 via EGL. Mesa software rendering works. Allow several GB of temporary storage and time for thousands of frames. Install Inter, Space Grotesk, DM Mono and DejaVu Sans for the main lettering. The source also names Barlow Condensed, Caveat and Cormorant Garamond. Fonts, graphics drivers and encoder versions can affect output. Use `restore.py` when you need the exact original bytes.

From this directory, prepare a virtual environment and try one shot of each format first.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash build.sh check
```

The picture build installs the locked npm dependencies in `work/`. The check creates both full mixes, captions, four GLBs, two camera clips and two finished frames in `work/review/18.jpg` and `work/vertical/still/60.jpg`.

| Command | Result |
| --- | --- |
| `bash build.sh all` | Both master renders plus captions in `work/out/` and `work/vertical/out/` |
| `bash build.sh wide` or `bash build.sh short` | One picture edit and both English mixes |
| `bash build.sh audio` | `work/mix.wav`, `work/vertical/final-mix.wav`, stems, captions and recording text |
| `bash build.sh scenes` | Static model exports under `work/scenes/` |
| `bash build.sh edit` | Both edits using previously rendered camera clips. Run a full build first. |
| `bash previews.sh` | Encode the two current English masters and their stereo mixes into `work/previews/` |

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
| Widescreen script and timings | `story.txt`, `lock.json`, `dialog.json`, `cues.json` |
| Short dialogue and captions | `vertical/script.txt`, `vertical/dialog.json`, `vertical/cc.txt`, `vertical/cc.py` |
| Scene export and final encoding | `glb.py`, `master.sh`, `vertical/finish.sh` |

Numeric rows in the Short’s script reuse zero-based lines from the widescreen dialogue. The last line starts at 266.776 s in the film and 97.419 s in the Short. Its music continues over the paper credits. When changing a performance, update the matching [dialogue stem](#english-soundtrack-and-dubbing), captions and recording script together.

### Rebuild the previous Kokoro soundtrack

`LEGACY_AUDIO=1 bash build.sh audio` restores the archived takes, uses the revised closing take in `source/takes/` and runs the previous procedural score. Run `bash build.sh audio` to return to the ElevenLabs mix. Only new Kokoro speech needs eSpeak NG and the two external [Kokoro ONNX v1.0 files](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0). Put them in a separate folder. To test changed dialogue, then render with the new performance, use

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

## Rebuild the localizations

French, Italian, Brazilian Portuguese, Japanese, Mandarin Chinese and Hindi use localized titles, diagrams, displays, credits and posters with their own voice mixes. The camera moves and performances follow the original edit. Follow the [shared dubbing instructions](../../README.md#dubbed-videos-and-summaries) with `--film three-points` or `--film short`. Spanish has a separate picture render with translated graphics and its own voice recordings.

### Tres puntos menos

The [Spanish film](watch/widescreen-es.mp4) has 95 captions. Elena answers «Ya lo veo» in the opening radio exchange. The [Spanish Short](watch/short-es.mp4) has its own script, 54 captions and localized graphics. The research titles stay in their original language. The site build converts the two Spanish SRT files to WebVTT for the original [film](captions/widescreen-es.vtt) and [Short](captions/short-es.vtt).

Elena, Tom and Ruth speak Castilian Spanish. Elena’s voice is higher and more expressive, while Ruth speaks in a lower register at a steadier pace. The dry recordings for the [film](source/es/voices.flac) and [Short](source/es/short/voices.flac) contain 70 and 36 lines respectively, in mono at 24 kHz from picture start. Both cuts keep the music and effects of their English originals.

The stereo masters are `work/spanish/out/Tres-puntos-menos.mp4` and `work/spanish/short/out/Tres-puntos-menos-Short.mp4`.

#### Build the Spanish editions

Run these commands from `films/three-points/`. The mixer needs Python 3.10+, NumPy, SciPy, Git and FFmpeg. It restores the matching score and effects stem and reads the included voices. The film builds in `work/spanish/` and the Short in `work/spanish/short/`. Put `short` before any action to select the vertical edit.

| Command | Result |
| --- | --- |
| `bash build-es.sh audio` | Individual WAVs in `takes/`, stereo `dialogue-es.wav` with radio and room effects, `mix.wav`, and the script and SRT in `out/` |
| `bash build-es.sh short audio` | The same files for the Short, using its own timing and score |
| `bash build-es.sh dub /path/to/spanish-picture.mp4` | Replace the soundtrack on a matching 4:40 Spanish cut. The supplied picture must already include the current titles and captions. |
| `bash build-es.sh check` | Test the audio, render sample shots and compose the title frame in `review/18.jpg` |
| `bash build-es.sh short check` | Test the Short mix and compose the pressure replay in `still/60.jpg` |
| `bash build-es.sh all` | Render the full Spanish master from source in `out/Tres-puntos-menos.mp4` |
| `bash build-es.sh short all` | Render the vertical master in `out/Tres-puntos-menos-Short.mp4` |
| `bash previews.sh es` | Encode the Spanish master and its stereo mix into `work/previews/widescreen-es.mp4` |
| `bash previews.sh short-es` | Encode the vertical master and its stereo mix into `work/previews/short-es.mp4` |

The Spanish picture renderer in [source/es](source/es) uses macOS on Apple Silicon, Xcode Command Line Tools, Node.js 24 with npm, Pillow and FFmpeg with libx264. [fonts.cjs](source/es/fonts.cjs) looks for Roboto Regular and Bold, Arial Bold and Courier New Bold in `work/spanish/fonts/` or the macOS font folders. Move the relevant `clips/` folder aside after changing cameras or screens. Run `bash build-es.sh edit` or `bash build-es.sh short edit` to reuse clips after changing overlays or subtitles. Copy reviewed previews into `watch/` and updated scripts and SRTs into `captions/`.

#### Edit the Spanish dialogue

The film uses [cues.json](source/es/cues.json) and the [widescreen timing](source/lock.json). The Short uses [cc.txt](source/es/short/cc.txt) with one row per [vertical performance](source/vertical/dialog.json). A vertical bar starts a new caption and a slash starts a new line. Adjust split times in [dialogue.py](source/es/dialogue.py) and chart text in [labels.json](source/es/short/labels.json).

Only new speech needs Piper. Download the `.onnx` and matching `.onnx.json` files from both [Davefx](https://huggingface.co/rhasspy/piper-voices/tree/main/es/es_ES/davefx/medium) and [Sharvard](https://huggingface.co/rhasspy/piper-voices/tree/main/es/es_ES/sharvard/medium) to the same folder. Use a separate Python 3.12 environment for synthesis.

```sh
python3 -m pip install -r voice-es-requirements.txt
export PIPER_DIR=/absolute/path/to/model-folder
bash build-es.sh voices
bash build-es.sh short voices
```

[voice.py](source/es/voice.py) controls the cast, pronunciation and pace. Review each new `voices.flac` in the corresponding working directory. Copy approved performances back to `source/es/` or `source/es/short/` before rebuilding. Each build refreshes its working copy from source.

Tom uses [Davefx](https://huggingface.co/rhasspy/piper-voices/blob/main/es/es_ES/davefx/medium/MODEL_CARD) (CC0 dataset). Elena and Ruth use two blends of the [Sharvard](https://huggingface.co/rhasspy/piper-voices/raw/main/es/es_ES/sharvard/medium/MODEL_CARD) speakers with adjusted question intonation. The training corpus is [Sharvard_IJA](https://doi.org/10.7488/ds/75) by Vincent Aubanel, Maria Luisa García Lecumberri and Martin Cooke, LISTA Consortium (2014), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).

## Research and credits

The plant, people and trial are fictional. The workbook pairs 253 snapshots from the [Distillation tower dataset on OpenMV.net](https://openmv.net/info/distillation-tower) (contact Kevin Dunn) with a constructed yield. See [engineering notes](research/Research-notes.txt) for assumptions, data attribution and model limitations. To repeat the numerical checks, run

```sh
python3 -m pip install -r research/requirements.txt
python3 research/check_case.py research/distillation_tower_noise_paper.xlsx
```

The film draws on [Mowbray et al. (2022)](https://doi.org/10.1039/D1RE00541C) and [Vallerio, del Rio Chanona and Navarro-Brull (2026)](https://doi.org/10.1016/j.dche.2026.100290). Character meshes derive from the [MakeHuman](https://github.com/makehumancommunity/makehuman) CC0 base and targets. The scenes use [Three.js](https://threejs.org/). The English soundtrack combines ElevenLabs voices, music and Sound Effects v2 with plant ambience and effects from the production scripts. See the [site credits](../../credits.html) for research material attribution.
