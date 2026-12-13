# The Fourth Point

East Quay III · 6:32 · 24 fps

Maya Ellis has until six to keep a year of work at East Quay. She has four pilot trials, a new product and no records. With Tom retiring, Leo Grant has to work out which of the things Tom is leaving him he really needs.

## English original and localizations

| Language | Watch film | Film files |
| --- | --- | --- |
| **English (original)** | [The Fourth Point](https://industrialdata.org/films/the-fourth-point/) | [MP4](watch/widescreen.mp4) · [Transcript](captions/Recording-script.txt) · [SRT](captions/The-Fourth-Point.en.srt) |
| Español | [El cuarto punto](https://industrialdata.org/es/films/the-fourth-point/) | [MP4](watch/widescreen-es.mp4) · [Transcript](captions/Guion-es.txt) · [SRT](captions/The-Fourth-Point.es.srt) |
| Français | [Le quatrième point](https://industrialdata.org/fr/films/the-fourth-point/) | [MP4](watch/widescreen-fr.mp4) · [Transcript](captions/widescreen-fr.txt) · [WebVTT](captions/widescreen-fr.vtt) |
| Italiano | [Il quarto punto](https://industrialdata.org/it/films/the-fourth-point/) | [MP4](watch/widescreen-it.mp4) · [Transcript](captions/widescreen-it.txt) · [WebVTT](captions/widescreen-it.vtt) |
| Português (Brasil) | [O quarto ponto](https://industrialdata.org/pt-br/films/the-fourth-point/) | [MP4](watch/widescreen-pt-br.mp4) · [Transcript](captions/widescreen-pt-br.txt) · [WebVTT](captions/widescreen-pt-br.vtt) |
| 日本語 | [４つ目の点](https://industrialdata.org/ja/films/the-fourth-point/) | [MP4](watch/widescreen-ja.mp4) · [Transcript](captions/widescreen-ja.txt) · [WebVTT](captions/widescreen-ja.vtt) |
| 简体中文 | [第四个点](https://industrialdata.org/zh/films/the-fourth-point/) | [MP4](watch/widescreen-zh.mp4) · [Transcript](captions/widescreen-zh.txt) · [WebVTT](captions/widescreen-zh.vtt) |
| हिन्दी | [चौथा बिंदु](https://industrialdata.org/hi/films/the-fourth-point/) | [MP4](watch/widescreen-hi.mp4) · [Transcript](captions/widescreen-hi.txt) · [WebVTT](captions/widescreen-hi.vtt) |

## English Blender edition

The English player and download use the [Blender cut](https://github.com/industrial-data/web/tree/748713d1e1be9328e90767e33d843a30912f8cc249623607348e32d00479edf0/films/blender/the-fourth-point) at 1920 × 1080 and 24 fps. The [project](https://github.com/industrial-data/web/blob/748713d1e1be9328e90767e33d843a30912f8cc249623607348e32d00479edf0/films/blender/the-fourth-point/The%20Fourth%20Point.blend), [five audio tracks](https://github.com/industrial-data/web/tree/748713d1e1be9328e90767e33d843a30912f8cc249623607348e32d00479edf0/films/blender/the-fourth-point/soundtrack) and [rebuild guide](https://github.com/industrial-data/web/blob/748713d1e1be9328e90767e33d843a30912f8cc249623607348e32d00479edf0/films/blender/the-fourth-point/README.md) are on the production branch. The English voices, score and effects use ElevenLabs. The seven optional subtitle tracks named `english-cut-*.vtt` follow this edit. The seven dubbed films retain their own pictures, performances and transcripts.

## Development and earlier editions

The [story treatment](STORY.md) and [two storyboard triptychs](art/prompts.md) document the development of the finale. The [screenplay](source/story.txt) assigns each line to a speaker and gives the following pause in seconds. A is Maya, L is Leo, E is Elena, M is Ruth and T is Tom. The five characters use synthetic voices in all eight languages. The original plant and four returning performers come from [Three Points](../three-points/README.md) and [Ten High](../ten-high/README.md).

The earlier Three.js edition and the dubs use sets that include the archive, pilot station, coating tank, four-place sample rack and passenger ferry. [Three.js](source/sets.cjs) constructs the scenes. The [motion tracks](source/motion.cjs) animate the cast, gauges, archive drawer, sliding key and ferry. Speech energy drives the jaw movements. The production uses simplified facial animation. The artwork guided staging and lighting. All movie shots use animated 3D geometry with composited diagrams and captions. The [English poster](watch/widescreen.webp) shows Maya and Tom on the quay in the Blender film.

## Review guide

| Time | Story beat |
| --- | --- |
| 00:00 | The archive key and Tom’s replacement |
| 00:35 | What a failed production run would cost |
| 01:02 | A new coating with no historical data |
| 01:47 | A fourth trial left open |
| 02:18 | Three samples and an uncertain map |
| 02:51 | The fake sensor and repeated forest fits |
| 03:36 | How a length scale can flag an uninformative input |
| 04:13 | Leo checks the signed brief |
| 04:35 | Three possible moves and one remaining trial |
| 05:30 | A key changes hands and Tom takes the ferry |
| 06:08 | Leo’s reply and the role of industrial AI |
| 06:15 | The coating surface, nine fixed settings and research credits |

## Which measurements are in the film?

The paper is [All you need is noise — from feature selection to explainable industrial AI](../../papers/noise.pdf#page=10), Mattia Vallerio, Antonio del Rio Chanona and Francisco J. Navarro-Brull, *Digital Chemical Engineering* 18 (2026) 100290. [DOI](https://doi.org/10.1016/j.dche.2026.100290) · [Companion data and notebooks](https://github.com/industrial-data/all-you-need-is-noise/tree/0ec78fd4aa2c0cab0c202f1211190cb835c24a40) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The film adapts the examples, relabels the coded inputs and creates new plots. All people, deadlines, costs, document searches, coating tests and acceptance criteria are fictional.

### The pilot

Elena’s two-factor plan includes four corners, four edge midpoints and four centre runs. Removing three repeats leaves nine settings, including the centre to check curvature. The pilot has enough material for four trials. The team assumes steady operating conditions and calibrated sensors. Without replication, it cannot estimate pure error from the trial data.

The [simulation](https://github.com/industrial-data/web/blob/748713d1e1be9328e90767e33d843a30912f8cc249623607348e32d00479edf0/films/blender/the-fourth-point/experiment.py) adapts the study response for a fictional coating. It rotates and shifts the response relative to the pilot axes and changes the scale. The three starting points span a triangle. The film deliberately illustrates a surface whose high scores fall between the fixed grid settings. A Gaussian process fitted to those three scores predicts 0.76 for the best of three allowed new settings. Trial four returns 0.93. Repeats and neighbouring trials are still needed before scale-up.

| Pilot trial | Flow, X1 | Temperature, X2 | Simulated score |
| --- | ---: | ---: | ---: |
| 1 | −1.10 | +2.88 | 0.628682 |
| 2 | +0.50 | +0.06 | 0.798575 |
| 3 | +1.75 | +1.39 | 0.630272 |
| 4 | +0.50 | +0.67 | 0.933042 |

The closing chart shows the [nine fixed settings](https://github.com/industrial-data/web/blob/748713d1e1be9328e90767e33d843a30912f8cc249623607348e32d00479edf0/films/blender/the-fourth-point/assets/fixed-comparison.csv) for comparison. In this example the highest corner scores 0.62 and the centre scores 0.64. A fitted response surface can suggest further trials between these settings. This illustrative result does not establish a general advantage for active learning.

### The two research examples

The separate 16-run study uses 1,000 forest fits with a fresh random column each time. The gold values in the table are examples. The [rankings](https://github.com/industrial-data/web/blob/748713d1e1be9328e90767e33d843a30912f8cc249623607348e32d00479edf0/films/blender/the-fourth-point/assets/noise-ranks.csv) come from the original study. Noise outranks flow in 517 fits, temperature in 60 and the deliberately irrelevant third factor in all 1,000. A real effect can look small if the sampled points miss the sensitive region.

The Gaussian process length scales come from a different simulation with nine starting points. Four pilot trials are too few to judge convergence from those length scales. The [engineering notes](https://github.com/industrial-data/web/blob/748713d1e1be9328e90767e33d843a30912f8cc249623607348e32d00479edf0/films/blender/the-fourth-point/REFERENCES.md) document both analyses and the pilot coordinates.

## Rebuild the earlier Three.js cut

The following steps build the original timing reference and can overwrite the English files. Use a separate checkout for that build. For the current English film use the [Blender instructions](https://github.com/industrial-data/web/blob/748713d1e1be9328e90767e33d843a30912f8cc249623607348e32d00479edf0/films/blender/the-fourth-point/README.md#rebuild-locally).

Keep this directory next to the first two films and retain the [site data extract](../../scripts/figure_data/noise-film.json). The reference build uses Apple Silicon macOS, Xcode Command Line Tools, Python 3.12, Node.js 24 and the locked Node dependencies from the first film. See its [font setup](../three-points/source/es/fonts.cjs) and [Kokoro ONNX v1.0 file checksums](../three-points/README.md). Place the two model files in a separate folder. The working directory contains the large intermediate files and is ignored by Git.

```sh
python3.12 -m venv work/env
source work/env/bin/activate
python3 -m pip install -r requirements.txt
export KOKORO_DIR=/path/to/model-folder
bash build.sh all
```

The stages are `analysis`, `audio`, `cameras`, `stills`, `edit` and `verify`. Run `bash build.sh analysis --refresh` to recheck the workbooks and regenerate the paired importance differences from the pinned companion checkout beside this repository. The default build uses the included differences. To replace one performance use, for example, `bash build.sh cameras 91-key`, then repeat stills, edit and verification. Rebuild all cameras if dialogue timing changes and revise the fixed cues in [shots.py](source/shots.py) and [mix.py](source/mix.py) as needed.

The edit produces a 1920 × 1080 master at `work/out/The-Fourth-Point.mp4` and a 1280 × 720 web copy at `watch/widescreen.mp4`. 3D footage renders at 1536 × 648 before scaling to the scope window and adding full-resolution graphics and the caption area. Both deliveries use H.264 and 48 kHz AAC stereo. Verification decodes each frame, checks every subtitle window, compares each shot to its proof and measures the agreement of all dialogue intervals with the mix.

The character meshes derive from MakeHuman’s CC0 base and targets. [Three.js licence](../../licenses/three.txt). Music, effects and industrial ambience are synthesized by the included mixer.

## Rebuild the localizations

French, Italian, Brazilian Portuguese, Japanese, Mandarin Chinese and Hindi use localized titles, diagrams, displays, credits and posters with their own voice mixes. The camera moves and performances follow the original edit. Follow the [shared dubbing instructions](../../README.md#dubbed-videos-and-summaries) with `--film the-fourth-point`. Spanish has a separate picture render with translated graphics and its own voice recordings.

### El cuarto punto

The Spanish version has its own performances, lip motion, [set textures](source/es/screens.json), [charts and titles](source/es/graphics.json), poster and subtitles. The [Spanish subtitle track](captions/The-Fourth-Point.es.vtt) follows the dialogue in the English original. The Spanish player has open captions timed to the dub.

Run `bash build.sh spanish` with the same dependencies as the English build. The [dialogue recording](source/es/voices.flac) and [timings](source/es/lengths.json) are included. The stages are `audio cameras stills edit verify`. Verification delivers the Spanish master to `work/out/El-cuarto-punto.mp4`, the web edition to `watch/` and the transcript and captions to `captions/`. The stage in `work/spanish/` caches camera shots. Move affected clips out of `work/spanish/work/clips/` before re-rendering a changed performance or set.

To record new lines, edit [the timed Spanish script](source/es/script.txt), install the [optional voice dependencies](../three-points/voice-es-requirements.txt) and set `PIPER_DIR` to the [first film’s Spanish voice models](../three-points/README.md#tres-puntos-menos). Run `python3 -B source/es/record.py` before rebuilding. The first two times on each line are the original in and out points in seconds. The recording process fits each new take to the cut.

Tom uses [Davefx](https://huggingface.co/rhasspy/piper-voices/blob/main/es/es_ES/davefx/medium/MODEL_CARD) (CC0 dataset). Ruth, Elena and Maya keep their [Sharvard](https://huggingface.co/rhasspy/piper-voices/raw/main/es/es_ES/sharvard/medium/MODEL_CARD) voices from *Diez seguidos*. Leo uses a fourth speaker blend. The [Sharvard_IJA](https://doi.org/10.7488/ds/75) corpus by Vincent Aubanel, Maria Luisa García Lecumberri and Martin Cooke, LISTA Consortium (2014), is licensed under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
