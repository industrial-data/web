# Ten High

East Quay II · 6:12 · 24 fps

On her first morning at East Quay, Maya Ellis makes a promise to her father. If something seems wrong, she will say it out loud. A truck is waiting and the last ten batches all have high residual solvent. When the evidence points to the agitator, keeping that promise means questioning Tom himself.

## English original and localizations

| Language | Watch film | Film files |
| --- | --- | --- |
| **English (original)** | [Ten High](https://industrialdata.org/films/ten-high/) | [MP4](watch/widescreen.mp4) · [Transcript](captions/Recording-script.txt) · [SRT](captions/Ten-High.en.srt) |
| Español | [Diez seguidos](https://industrialdata.org/es/films/ten-high/) | [MP4](watch/widescreen-es.mp4) · [Transcript](captions/Guion-es.txt) · [SRT](captions/Ten-High.es.srt) |
| Français | [Dix lots de suite](https://industrialdata.org/fr/films/ten-high/) | [MP4](watch/widescreen-fr.mp4) · [Transcript](captions/widescreen-fr.txt) · [WebVTT](captions/widescreen-fr.vtt) |
| Italiano | [Dieci di fila](https://industrialdata.org/it/films/ten-high/) | [MP4](watch/widescreen-it.mp4) · [Transcript](captions/widescreen-it.txt) · [WebVTT](captions/widescreen-it.vtt) |
| Português (Brasil) | [Dez seguidos](https://industrialdata.org/pt-br/films/ten-high/) | [MP4](watch/widescreen-pt-br.mp4) · [Transcript](captions/widescreen-pt-br.txt) · [WebVTT](captions/widescreen-pt-br.vtt) |
| 日本語 | [１０バッチ連続](https://industrialdata.org/ja/films/ten-high/) | [MP4](watch/widescreen-ja.mp4) · [Transcript](captions/widescreen-ja.txt) · [WebVTT](captions/widescreen-ja.vtt) |
| 简体中文 | [连续十批超标](https://industrialdata.org/zh/films/ten-high/) | [MP4](watch/widescreen-zh.mp4) · [Transcript](captions/widescreen-zh.txt) · [WebVTT](captions/widescreen-zh.vtt) |
| हिन्दी | [लगातार दस बैच](https://industrialdata.org/hi/films/ten-high/) | [MP4](watch/widescreen-hi.mp4) · [Transcript](captions/widescreen-hi.txt) · [WebVTT](captions/widescreen-hi.vtt) |

## English soundtrack and dubbing

The English web and [Blender editions](https://github.com/industrial-data/web/tree/ec5d9db19d88646f1fec6873ae5154311ae24d4bff6d4a1b08e580a1adaba59b/films/blender/ten-high) share the same 6:12 mix. ElevenLabs supplied the four voices, instrumental score and new sound effects. The web edition keeps its original Three.js picture, captions and seven subtitle options. The seven dubbed versions retain their earlier soundtracks.

The [production guide](https://github.com/industrial-data/web/tree/ec5d9db19d88646f1fec6873ae5154311ae24d4bff6d4a1b08e580a1adaba59b/films/blender/ten-high#english-soundtrack) links the [five separate 48 kHz stereo tracks](https://github.com/industrial-data/web/tree/ec5d9db19d88646f1fec6873ae5154311ae24d4bff6d4a1b08e580a1adaba59b/films/blender/ten-high/soundtrack), cue sheet and mixer. To change the performance, replace only the dialogue. Keep the score, plant and radio ambience, scene effects and suspense cues. The production branch retains the original web film as the timing reference.

## The Three.js edition

All 74 shots use animated Three.js scenes. The gate, truck, sample vials, covered dryer, shift notebook and final conversation at the quay are modeled in [scenes.cjs](source/scenes.cjs). The [first film](../three-points/README.md) supplies the plant, control room, suits and MakeHuman-derived CC0 characters. Maya has an amber helmet stripe, an auburn bun and a blue uniform. Ruth has a red helmet stripe and uses a radio. Tom and Elena retain their models from the original film.

[Camera plans](source/takes.py) and [Three.js animation](source/motion.cjs) control the performances, gaze changes, breathing, blinks and the truck departure. The dialogue envelope drives a small jaw motion. The renderer uses the same offline rasterizer as the Spanish edition of *Three Points*. The wet bed uses a separate particle solver. The compositor draws text and analytical overlays with Canvas. The poster uses a frame of the opening conversation. The localizations share the earlier score, plant ambience and effects. Each has its own dialogue mix and caption timings.

The [14 original concept images](art/) and [generation prompts](art/prompts.md) remain available for future sequels. The film and poster build independently of that directory.

## What the records establish

The [pinned dryer CSV](https://github.com/industrial-data/predictor-explainer/blob/3a67b66a9a7b4bf869d0aa6edf544d0ed090cce6/data/dryer_dataset_imanol_et_al_2022.csv) contains 9,269 rows and 71 distinct batch results. Runs 62 through 71 carry the High-Solvent label. The final result is 5.28%. No release limit is inferred.

* At minute 70, batch 12 is cooling, batch 71 is heating and batch 34 is deagglomerating. For visual overlays, [analysis.py](source/analysis.py) uses 31 positions within each phase, preserving the original endpoints and keeping phase transitions separate.
* The forest uses the original observations. Each of ten channels contributes a mean, minimum, maximum, sample standard deviation and coefficient of variation in each phase. That gives 150 features per batch. A zero mean leaves the coefficient undefined.
* A seeded normal noise channel supplies 15 more features. In this 600-tree fit, the heating torque coefficient of variation has 16.62% of total impurity importance. Mean torque during deagglomeration has 5.28%. The highest noise feature has 1.41%. These scores describe one exploratory fit to all 71 batches. The noise comparison provides context for the ranking. It cannot establish significance, predictive accuracy on new batches or causality.
* The team considers whether wetter material could itself raise torque. The cyclic recipe and controller response complicate causal interpretation. The incoming solvent content is unknown. The hold, the truck and the proposed supervised trial are fictional. Savings in fuel and material are goals for the trial.

The [RSC chapter](https://books.rsc.org/books/edited-volume/2150/chapter/7858985/Industrial-Data-Science-for-Batch-Reactor) and [preprint, figure 8](https://arxiv.org/abs/2209.09660) inform the investigation. The film credits Salvador García-Muñoz and colleagues for the [industrial case](https://doi.org/10.1021/ie0300023) and [trajectory alignment study](https://doi.org/10.1016/j.jprocont.2011.07.013), and Vallerio and colleagues for [noise screening](https://doi.org/10.1016/j.dche.2026.100290). The feature ranking above is a new calculation for the film.

## Dryer temperature at 2:10

The film separates batch 71 by phase before summarizing its measured dryer temperature. The dashed line marks each mean. Shading extends one sample standard deviation above and below it. The four missing readings at minutes 4–7 leave a gap in the first trace. They are excluded from the calculations.

| Phase | Minutes | Readings | Mean °C | Minimum °C | Maximum °C | Sample SD °C | SD ÷ mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Break up cake | 0–46 | 43 | 23.94 | 16.44 | 26.41 | 1.93 | 8.1% |
| Heat | 47–75 | 29 | 61.28 | 28.29 | 86.28 | 17.69 | 28.9% |
| Cool | 76–111 | 36 | 63.08 | 38.94 | 86.23 | 13.51 | 21.4% |

The last column reproduces the model feature calculated on the recorded Celsius scale. It depends on the temperature scale and should only be interpreted as a feature of that encoding. One sensor contributes 15 inputs. Repeating this for ten signals gives 150 columns. Median and interquartile range would be options for a separate robustness check. They are outside this model’s five statistics.

## Inside the dryer

The first cutaway starts at 1:02. The drive returns at 3:00. At 4:23 the camera looks along the shaft as the team discusses resistance to the paddles.

[rig.cjs](source/rig.cjs) builds a horizontal dryer, a guarded drive, opposed paddles, a condenser and a receiver. [bed.cpp](source/bed.cpp) settles 10,500 parcels, then advances them six times per frame. Gravity, collisions, friction and adhesion determine their motion. Different sizes, masses and tackiness let some pieces drop while others briefly follow the steel. Links between damp clumps stretch and break. [cake.h](source/cake.h) draws the shrinking bridges, rough surfaces and contact shadows. [steel.h](source/steel.h) supplies the reflections.

The scene uses a recorded initial speed of 8.01 rpm as a visual reference. The vessel geometry, parcel sizes, cohesion and moisture appearance are illustrative. The simulation makes no engineering prediction of torque, solvent removal or particle size distribution.

## Build and review the English original

The following commands rebuild the original Three.js production with its earlier Kokoro mix. To restore the current English audio, copy the audio stream from the [finished Blender film](https://github.com/industrial-data/web/blob/ec5d9db19d88646f1fec6873ae5154311ae24d4bff6d4a1b08e580a1adaba59b/films/blender/ten-high/Ten%20High%20-%20Blender.mp4) onto the 6:12 web picture with FFmpeg using the web film as the first input, the Blender film as the second, and `-map 0:v:0 -map 1:a:0 -c copy -movflags +faststart`. Write to a new MP4 and check it before replacing the player copy.

Run from this directory. The reference build uses Apple Silicon macOS, Xcode Command Line Tools, Node.js 24 with npm, Python 3.12 and eSpeak NG. Keep the sibling Three Points source. The build reuses its locked Node dependencies or installs them in the local work directory. Use Roboto Regular and Bold, Arial Bold and Courier New Bold in the locations listed in [fonts.cjs](../three-points/source/es/fonts.cjs), or place those files in `work/fonts/`.

Install [Kokoro ONNX v1.0](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) separately. Set `KOKORO_DIR` to the directory containing `kokoro-v1.0.onnx` and `voices-v1.0.bin`. The [first film's notes](../three-points/README.md) list their checksums.

```sh
python3.12 -m venv .venv-ten-high
source .venv-ten-high/bin/activate
python3 -m pip install -r requirements.txt
export KOKORO_DIR=/path/to/model-folder
bash build.sh all
```

The included [data extract](source/data.json) is sufficient to render the film. To recalculate it, run `bash build.sh analysis` with the predictor-explainer checkout next to this site's repository, or set `RESEARCH_CHECKOUTS` to its parent. The source reader checks the CSV against the pinned Git object before computing anything.

| Command after setup | Result |
| --- | --- |
| `bash build.sh audio` | Dialogue takes, stereo mix, transcript and timed captions |
| `bash build.sh cameras` | Three.js sets and motion, simulation cache, camera footage and poster |
| `bash build.sh stills` | Review frames for all shots, or append individual times in seconds |
| `bash build.sh closeup` | Silent 16-second study in `work/out/Dryer-cutaway.mp4` |
| `bash build.sh edit` | 1080p master in `work/out/Ten-High.mp4` and 720p player copy in `watch/widescreen.mp4` |
| `bash build.sh verify` | Decodes both cuts, compares each shot with the review frames and checks timestamps, captions and the dialogue mix |

The local work directory is ignored by Git. It caches the bed, camera clips and 12-second edit segments. After changing sets, motion or simulation, move the work directory aside for a fresh build. To update a few shots, move their clips aside and rerun cameras, stills, edit and verify. The edit fingerprints the source clips and graphics to refresh their segments. Keep any masters you want to retain. Rebuild the website from the repository root with `python3 -B scripts/build_lessons.py` after editing the English page or any translation.

## Rebuild the localizations

French, Italian, Brazilian Portuguese, Japanese, Mandarin Chinese and Hindi use localized titles, diagrams, displays, credits and posters with their own voice mixes. The camera moves and performances follow the original edit. Follow the [shared dubbing instructions](../../README.md#dubbed-videos-and-summaries) with `--film ten-high`. Spanish has a separate picture render with translated graphics and its own voice recordings.

### Build the Spanish edition

*Diez seguidos* continues [Tres puntos menos](https://industrialdata.org/es/films/three-points/). Tom, Elena and Ruth keep their Castilian Spanish voices. Maya joins the cast. The dub has 89 lines and 107 captions timed to the 6:12 cut. The [Spanish subtitle track](captions/Ten-High.es.vtt) follows the dialogue in the English original. The plant signs, screens, charts and credits are in Spanish. The publication titles keep their original wording.

The [Spanish dialogue](source/es/voices.flac) is a 24 kHz mono track from picture start. [The recording script](source/es/record.py) reuses the [first film’s voice settings](../three-points/source/es/voice.py). Tom uses [Davefx](https://huggingface.co/rhasspy/piper-voices/blob/main/es/es_ES/davefx/medium/MODEL_CARD) (CC0 dataset). Elena and Ruth use their original [Sharvard](https://huggingface.co/rhasspy/piper-voices/raw/main/es/es_ES/sharvard/medium/MODEL_CARD) speaker blends and vocal settings. Maya uses a third blend with a higher register. The [Sharvard_IJA](https://doi.org/10.7488/ds/75) training corpus by Vincent Aubanel, Maria Luisa García Lecumberri and Martin Cooke, LISTA Consortium (2014), is licensed under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).

Run `bash build.sh spanish` with the same Python and Node dependencies. The included FLAC and [timing file](source/es/lengths.json) supply the dialogue, so this build needs no speech model. It uses `work/spanish/` for the separate mix, Spanish display textures, animated performances and graphics. The [screen labels](source/es/screens.json) and [chart labels](source/es/graphics.json) share the English timeline and measurements. The build verifies both Spanish encodes before copying the master to `work/out/Diez-seguidos.mp4`, the site copy and poster to `watch/`, and the transcript and SRT to `captions/`. To run individual stages, append any of `audio cameras stills edit verify` in order.

To record new Spanish lines, edit [script.txt](source/es/script.txt), install the [optional voice dependencies](../three-points/voice-es-requirements.txt) and set `PIPER_DIR` to the [first film’s Spanish models](../three-points/README.md#tres-puntos-menos). Run `python3 -B source/es/record.py` from this directory. This updates the source FLAC and timing file. Move affected character clips out of `work/spanish/work/clips/` before rebuilding the Spanish edition to refresh jaw motion.
