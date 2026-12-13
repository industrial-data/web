# The Fourth Point · East Quay III

[Watch in English](The%20Fourth%20Point%20-%20Blender.mp4) · [Open the Blender project](The%20Fourth%20Point.blend) · [Engineering review](REFERENCES.md)

[![Leo, the archive key, the pilot trial and the last ferry at East Quay](assets/review.jpg)](The%20Fourth%20Point%20-%20Blender.mp4#t=9.3)

The local export folder includes previews of the [opening shot](work/The%20Fourth%20Point%20-%20opening.mp4) and [the last ferry](work/The%20Fourth%20Point%20-%20ferry.mp4).

The English cut runs **6:32 at 24 fps**. The [original](https://github.com/industrial-data/web/blob/baeb05b/films/the-fourth-point/watch/widescreen.mp4) supplies the clock for 103 editorial segments. The revision groups these into 78 camera setups. The English edit changes 26 lines and adds Tom’s final thought over the ferry. The [103 lines](soundtrack/dialogue-en.csv) have [123 captions](soundtrack/The-Fourth-Point.en.srt). Tom’s answer about the handover and Maya’s follow-up use three retimed captions. The last two captions carry his reply over the ferry shot. The [trial table](assets/pilot.csv) gives all three forecasts and the measured result in the simulation.

| Time | Change |
| --- | --- |
| [00:00](The%20Fourth%20Point%20-%20Blender.mp4#t=0) and [05:37](The%20Fourth%20Point%20-%20Blender.mp4#t=337.74) | The camera moves over a settled key and split ring. The key moves and clinks when Leo pulls the tag. |
| [01:19](The%20Fourth%20Point%20-%20Blender.mp4#t=79) to [01:47](The%20Fourth%20Point%20-%20Blender.mp4#t=105.3) | The 12-run plan includes four centre runs. [Keeping one to check curvature](work/The%20Fourth%20Point%20-%20curvature.mp4) leaves nine runs, five over budget. |
| [01:55](The%20Fourth%20Point%20-%20Blender.mp4#t=115.7) and [02:46](The%20Fourth%20Point%20-%20Blender.mp4#t=166.4) | A [wide triangle](assets/triangle.jpg), uncertainty and a [proposed fourth trial](assets/choice.jpg) inside it |
| [02:30](The%20Fourth%20Point%20-%20Blender.mp4#t=150.25) | Tom speaks over the three samples and the unoccupied fourth slot |
| [03:08](The%20Fourth%20Point%20-%20Blender.mp4#t=188.15) | Network and four conditional profiles share the screen |
| [03:14](The%20Fourth%20Point%20-%20Blender.mp4#t=194.5) to [03:36](The%20Fourth%20Point%20-%20Blender.mp4#t=216) | [Watch the random column change](work/The%20Fourth%20Point%20-%20noise.mp4). The [settings and scores](assets/refits.jpg) stay fixed. [The rankings](assets/screening.jpg) show a close call for flow. X3 is irrelevant here. |
| [03:36](The%20Fourth%20Point%20-%20Blender.mp4#t=216) to [04:12](The%20Fourth%20Point%20-%20Blender.mp4#t=252) | [Length scales](assets/length-scales.jpg) and [stopping](assets/stopping.jpg) |
| [04:30](The%20Fourth%20Point%20-%20Blender.mp4#t=270.2) | The signed brief carries Ruth’s handwritten approval |
| [04:35](The%20Fourth%20Point%20-%20Blender.mp4#t=275.6) | The highest of [three forecasts](assets/presets.jpg) is 0.76. The [fourth trial](assets/update.jpg) returns 0.93. |
| [06:05](The%20Fourth%20Point%20-%20Blender.mp4#t=365.3) | Travelling waves, current, reflections and hull-following wake |

[Review the maths](work/The%20Fourth%20Point%20-%20maths.mp4) in nine chapters, running 3 minutes 57.5 seconds. [The local review copy](work/The%20Fourth%20Point%20-%20changes.mp4) collects seven excerpts in 60.75 seconds. The [technical notes](REFERENCES.md) cover the model assumptions and the difference between the two experiments.

[Watch the handover and the closing sequence](work/The%20Fourth%20Point%20-%20ending.mp4) in the local export folder. The [closing card](assets/closing.jpg) at 06:08 returns to Leo’s reply when he takes the key. The [next card](assets/grid.jpg) compares the four simulated trials with the nine distinct settings of the fixed design. The [first fit](assets/prior-map.jpg) uses only the first three measurements.

## Review and edit

Keep the screening MP4, `assets/` and `soundtrack/` beside the Blender file. Textures are packed. The media links are relative. In Blender 5.3.1 the scene selector offers three views.

| Scene | Use |
| --- | --- |
| **East Quay III** | Inspect Leo, the archive, pilot skid, production tank, laboratory and ferry in 3D. The camera supplies 44 new setups across 69 segments. It holds between them while the edit uses archived footage. |
| **Clean cut** | Use the Video Sequencer for all 103 timed segments. Channel 6 contains the cut-down Film II footage. Channel 7 refers to the new 3D scenes. The editorial moves on still inserts, grade, graphics and captions are applied in the finishing pass. |
| **Picture review** | Play the graded, captioned picture against the five linked audio tracks. Channel 6 supplies video only. |

Blender frame 1 is frame 0 in the [original edit list](../plans/the-fourth-point.csv). The [shot map](plan.py) joins 25 adjacent intervals and keeps [the English graphics](education.cjs) on screen across changes of speaker. All four returning characters come from the [Ten High footage](assets/East%20Quay%20selects.mp4). The [reel map](assets/selects.csv) lists 3,025 source positions across 34 reused shots. The [conform](conform_cast.py) uses native 24 fps trims for 24 of those shots and motion-compensated interpolation of adjacent images for ten shorter sources. Every sequence advances at a constant rate without holds or jumps. Angles can recur and the mouths in the reused takes only approximate the new words. The reel is included so normal rebuilds need no Film II render cache.

[Leo Grant](leo.py) is the only new character. He uses the series’ MakeHuman CC0 base, protective eyewear and clothing construction. His jaw follows the new performance. The [archive](archive.py), [pilot hall](pilot.py), [laboratory](qc.py) and [river](river.py) use the first film’s shared materials, lighting and grade. See the [equipment notes](REFERENCES.md) for what the controls and measurements represent.

## English soundtrack

The returning actors use the same ElevenLabs voice IDs as [Ten High](../ten-high/README.md#english-soundtrack). Their recording sessions cover the dialogue in this script. Only Leo needed casting. No voices were cloned or designed. The [cue sheet](soundtrack/dialogue-en.csv) records each line, voice ID, target window and radio treatment.

| Character | ElevenLabs preset | Voice ID |
| --- | --- | --- |
| Maya Ellis | Jessica | `cgSgspJ2msm6clMCkdW9` |
| Tom Ellis | Roger | `CwhRBWXzGAHq8TQ4Fs17` |
| Elena Marín | Sarah | `EXAVITQu4vr4xnSDxMaL` |
| Ruth Shaw | Alice | `Xb7hH8MSUJpSbSDYk0k2` |
| Leo Grant | Liam | `TX3LPaxmHKxFdv7VOQHJ` |

Each stereo FLAC contains 18,816,000 samples per channel at 48 kHz. All five tracks start on frame 1 at unity gain.

| Channel | Contents |
| --- | --- |
| 1 · [Dialogue](soundtrack/dialogue-en.flac) | ElevenLabs v4 performances, room reflections and radio filtering |
| 2 · [Score](soundtrack/music.flac) | Eleven Music v2 chamber score with themes returning from Ten High at the investigation and the quay |
| 3 · [Ambience](soundtrack/effects.flac) | Plant and room tone, radio clicks and the original scene cues |
| 4 · [Scene effects](soundtrack/scene-effects.flac) | ElevenLabs sound effects for the key, pump, samples, cabinet, paper, keyboard, ferry and water |
| 5 · [Suspense](soundtrack/suspense.flac) | Short low accents around the choices and lab reveal |

The [source recordings and edit decisions](soundtrack/production/) support an offline rebuild. With NumPy, SciPy and FFmpeg available, `bash soundtrack/production/rebuild.sh` regenerates the stems. Set `AUDIO_PYTHON` and `FFMPEG` for alternative executable paths. The final timing sheet applies the revised lines over the original group recordings. The music and effects stems are unchanged.

Use `bash build.sh audio` for the stereo mix and a voice-free `work/score-effects.wav`. Audition a 392-second replacement with `bash build.sh audio --dialogue /path/to/voice.wav`. It writes a separate film in `work/dub/`. After changing the stems, `bash build.sh audio --apply` remuxes existing exports and verifies that the picture packets stay unchanged. These operations need no ElevenLabs connection.

## Rebuild locally

The production used Blender 5.3.1, Apple Silicon, Python 3.12 and Node 24. Keep a full Git checkout with [site data](../../../scripts/figure_data/noise-film.json) in the repository. Use the [Film I dependencies](../three-points/README.md#rebuild-locally) and [English editor setup](../README.md). Set `BLENDER`, `NODE` or `PYTHON` to override executable paths. Run from this directory. The first two commands prepare the shared checkout.

```sh
(cd ../three-points && PYTHON=python3.12 bash build.sh setup)
(cd .. && python3 handoff.py --prepare)
bash build.sh prepare
for unit in leo archive pilot qc river
do
  bash build.sh unit "$unit"
  bash build.sh render "$unit"
done
bash build.sh edit
bash build.sh project
bash build.sh check
bash build.sh verify
bash build.sh review
```

The standard pass uses 1,488 separate Cycles frames across 18 moving shots, 15 oversized insert plates and 11 backgrounds for animated graphics. Leo renders at 1024 × 432, the archive at 1152 × 486 and the moving instruments and ferry at 1280 × 540. The scope image is graded at 1536 × 648 before the editor composes the 1920 × 1080 presentation. Text and diagrams are drawn at delivery resolution.

The render resumes from `work/frames/`. Move affected images aside before rendering revised geometry. Use `bash build.sh proof pilot 77` for a single camera check after building that unit. Use `FORCE_EDIT=1 bash build.sh edit` to recompose all shots after changing graphics. For a higher sampling pass use `bash build.sh full`, then `FRAMES=full bash build.sh edit` and `FRAMES=full bash build.sh verify`. All passes retain the archived cast reel.

The teaching example is reproducible with `python3 experiment.py`. The optional `python3 check_study.py` audit uses openpyxl and the neighbouring `all-you-need-is-noise` Git checkout. See the [engineering notes](REFERENCES.md) for the exact source revision and notebook.

## Delivery checks

[Project checks](check.py) inspect the saved cameras, sequence strips, sample rack, controls, key, drawer and ferry. [Movie checks](verify.py) compare the complete edit with the [original captions](../../the-fourth-point/captions/The-Fourth-Point.en.srt), source data and encoded shot clips. The mixer checks audio length and clipping. The screening film measures **−15.0 LUFS integrated** with a **−2.2 dBTP** true peak. The Blender mixdown agreed with the master within one 16-bit step throughout the 392-second program.

The audit checks the original timing on every frame, compares the 38 revised caption windows against freshly typeset reference images and tests the other 85 against the original. It compares the first, middle and last pictures of every segment to the independently encoded clips. See [the transition measurements](assets/joins.csv) for the 25 joins that stay on one setup. Local export hashes are in `work/SHA256SUMS`.

This revision decoded all 9,408 frames at their original timestamps. All 123 caption intervals matched. The minimum correlation with the appropriate caption image was 0.99734. The 309 start, middle and end comparisons had a maximum mean luma difference of 2.15 on an 8-bit scale. The full film, master and comparison share the same 18,376 encoded audio packets.
