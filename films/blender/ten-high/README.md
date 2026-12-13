# Ten High · English Blender film

[Watch in English](Ten%20High%20-%20Blender.mp4) · [Compare pictures](compare.html) · [Open the project](Ten%20High.blend) · [Equipment and artwork review](REFERENCES.md) · [Mass balance](assets/mass-balance.csv)

[![Twelve frames from the gate, laboratory, dryer and shift at East Quay](assets/review.jpg)](compare.html?art#6.7)

The English widescreen film runs **6:12** at 24 fps. Its 74 shots occupy 8,928 frames. The original [Ten High edit](../../ten-high/watch/widescreen.mp4) at `baeb05b` supplies the edit clock, caption windows, charts, labels and credits. The Blender edition has its own [English soundtrack](#english-soundtrack). The site releases and other languages are unchanged.

## Review

Open `compare.html` in a browser with both local movies present. Use the shot selector to jump to any cut. Space starts or pauses playback. The arrow keys step by one frame. **Art + Blender** pairs each scene with the closest original concept image. Click the artwork to inspect it at full size. The player mutes the original film and plays the Blender soundtrack against both pictures.

The [Blender project](Ten%20High.blend) opens on the gate. Its timeline markers use the zero-based IDs from the [production shot list](../plans/ten-high.csv). Blender frame 1 is output frame 0. Play or scrub in camera view to see the animated sets. The camera renders the clean 2.37:1 image. The original English editor adds the mattes, typography and overlays after grading.

| Inspect | Relevant files |
| --- | --- |
| Cast, wardrobe, console bank, process yard, sky and grade shared with Film I | [Stage](../three-points/stage.py) · [Cast](../three-points/cast.py) · [Room](../three-points/room.py) · [Plant](../three-points/plant.py) · [Process structures](../three-points/process.py) · [Finish](../three-points/finish.py) |
| Maya, Ruth, Tom and Elena | [Performance and likeness](company.py) · [Original poses and pauses](../../ten-high/source/motion.cjs) |
| Apprentice card, result, HOLD state and handover | [Control room](gallery.py) · [Original display art](../../ten-high/source/screens.cjs) |
| Dryer, solids, recovery, QC sample rack and observers | [Process hall](hall.py) · [Agitator and bed](bed.py) · [Laboratory](lab.py) |
| Gate, truck, apron, estuary, quay and end-of-shift light | [Exteriors](outside.py) · [Camera and stage assembly](film.py) |
| Delivery and inspection | [Shot map](plan.py) · [Edit](finish.py) · [Scene checks](check.py) · [Movie checks](verify.py) |

The performers use the first film’s stylised meshes and animation method. The spoken lines and original mix guide the timing of the jaw, with separately keyed gaze, blink and head movement. The [technical review](REFERENCES.md) records the source dimensions, measured model clearances, display limits and distinctions between the teaching data and the animation.

## English soundtrack

Keep the [soundtrack folder](soundtrack/) and [screening MP4](Ten%20High%20-%20Blender.mp4) beside the Blender file. The textures are packed. The five 48 kHz stereo FLAC tracks are linked by relative path. Every track runs from frame 1 through 8,928, or 17,856,000 samples per channel. Select **Ten High • Picture review** in Blender to hear the tracks with the finished picture and captions. Channel 6 reads only the video from the MP4.

| Channel | Track | Contents |
| --- | --- | --- |
| 1 | [English dialogue](soundtrack/dialogue-en.flac) | All 89 lines with room reflections and radio filtering |
| 2 | [Music](soundtrack/music.flac) | Original instrumental score with the opening piano theme returning at the river |
| 3 | [Plant and radio](soundtrack/effects.flac) | Original room tone, machinery, footsteps, console cues and radio clicks |
| 4 | [Scene effects](soundtrack/scene-effects.flac) | Badge, lab vials, truck, dryer, steam, keys, pencil and water |
| 5 | [Suspense](soundtrack/suspense.flac) | Low descending accents, including the pause after Maya says “Wait” |

The English soundtrack uses ElevenLabs v4 for speech, Music v2 for the score and Sound Effects v2 for the scene sounds and low accents. The [English cue sheet](soundtrack/dialogue-en.csv) gives each line’s target window, speaker, voice and treatment. The [recording script](../../ten-high/captions/Recording-script.txt) and burned captions retain their original wording.

| Character | ElevenLabs voice | Voice ID |
| --- | --- | --- |
| Maya Ellis | Jessica | `cgSgspJ2msm6clMCkdW9` |
| Tom Ellis | Roger | `CwhRBWXzGAHq8TQ4Fs17` |
| Elena Marín | Sarah | `EXAVITQu4vr4xnSDxMaL` |
| Ruth Shaw | Alice | `Xb7hH8MSUJpSbSDYk0k2` |

### Replace only the dialogue

Run these commands from this folder using the Film I Python environment. The [mixer](soundtrack.py) works offline. It sums the stems at unity gain, checks duration and clipping, and copies the video stream without re-encoding it.

1. Record to the cue sheet and prepare one full-length stereo WAV or FLAC, including silence over the credits. Keep all four background tracks unchanged. The captions are part of the picture.
2. Run `bash build.sh audio --dialogue /path/to/voices.wav` to audition it in `work/dub/Ten High - Blender.mp4`. The current release stays intact.
3. For an approved English replacement, save the new 48 kHz stereo performance as `soundtrack/dialogue-en.flac`. Reopen the Blender project to reload channel 1. Run `bash build.sh audio --apply` to refresh the screening copy and any existing local master and comparison. Each video packet and timestamp is checked before replacement.

Run `bash build.sh audio` alone for the full mix in `work/mix.wav` and the voice-free background in `work/score-effects.wav`. These WAVs have exactly 372 seconds of audio. The Blender mixdown operator can append a short block of padding, so use the script for sample-accurate delivery.

## Rebuild locally

The production machine used Blender 5.3.1 with Metal, Apple Silicon, Python 3.12 and the first film’s Node and Python dependencies. Use the [Film I setup](../three-points/README.md#rebuild-locally) once per checkout. Fonts follow the [English handoff](../README.md). Preparation compiles the viscoelastic solver with clang++ and calibrates the volume on a temporary hall scene in Blender. If the original wet-bed cache is absent, it also builds the unchanged Apple SIMD solver to obtain the starting population. Set `BLENDER`, `PYTHON` or `NODE` to override executable paths.

Run from this directory. The regular render is resumable. If geometry changes, move the affected JPEGs out of `work/frames/` before rerendering. The edit reuses complete clips only while they are newer than their inputs.

```sh
(cd ../three-points && PYTHON=python3.12 bash build.sh setup)
bash build.sh prepare
bash build.sh project
bash build.sh check
for unit in gallery hall lab outside
do
  bash build.sh unit "$unit"
  bash build.sh render "$unit"
done
bash build.sh edit
bash build.sh verify
bash build.sh pair
```

For fast checks use `bash build.sh edges hall 14 15 56 63` after building the hall unit. For a different sampling pass, `bash build.sh full` renders all 8,928 clean exposures from the packed scene at 1920 × 810 and 32 samples. Finish that pass with `FRAMES=full bash build.sh edit` and `FRAMES=full bash build.sh verify`. Both variants write the same delivery names.

### Delivered picture

The Cycles pass uses AgX, denoising and the Film I grade. The actor, truck, equipment and moving camera shots use a separate render for each 24 fps frame. No frame interpolation was used. Eleven slow insert moves use oversized plates, and 22 animated graphics shots hold their backgrounds. The Ten High editor reads 1536 × 648 graded pictures and produces a 1920 × 1080 presentation with an active image of 1920 × 810.

| Clean exposures | Pixels | Samples |
| --- | ---: | ---: |
| Control room | 1024 × 432 | 8 |
| Yard, gate and quay | 1152 × 486 | 8 |
| Dryer and laboratory | 1280 × 540 | 12 |
| Insert plates | 2112 × 891 | 20 |
| Chart backgrounds | 1024 × 432 | 6 |

The full-quality encode is in `work/Ten High - master.mp4`. The smaller screening copy is `Ten High - Blender.mp4`. The optional review movie in `work/Ten High - side by side.mp4` shows the original on the left and Blender on the right. All three use a stream copy of the same AAC track. The ignored `work/` folder also contains the 74-shot sheet, side-by-side stills, caches and split render units.

### Verification

* The original MP4 SHA-256 is `b4edf663d191fb95973dd6ced27806b6ceeaa438959ce05e9287d43840679856`. The Blender AAC payload SHA-256 is `96c2bef88325063c9c89e98512d0a7224a2a952a14cacdc23e300f3aab3fd1e4`. Compare the 17,439 AAC packets against `work/mix.m4a` and the movie metadata against the original.
* The original particle cache and an independent build of [bed.cpp](../../ten-high/source/bed.cpp) produced the same SHA-256, `d488d69e0016c0b20fec305f33ae308e67bb8ab52ff8cbd37905362c213113b1`. The revised contact solver reads the first state and all radii from that cache. Its new trajectory file has SHA-256 `2f43a4f06b51745d125640628614fb305098a59cb7c7007e46ea1ce5bc1c850c`. Reopen the project to test shaft angle, surface and strand clocks, clearance, contact and camera positions.
* [The delivery audit](verify.py) checks original editor and screen sources, data and all 111 English SRT cues. It compares every picture timestamp, subtitle visibility on every frame and subtitle raster correlation while visible. It checks each shot’s first, middle and last pictures against its separately encoded cut, then hashes the 4,164 moving renders across 41 takes.

### Review results for this delivery

Both 1080p exports and the side-by-side file decoded through frame 8,928 on the original 24 fps clock. The video payloads and timestamps match their pre-soundtrack backups in `work/before-sound/`. All three carry the same new English AAC. The screening copy measures −14.9 LUFS integrated and −2.7 dBTP. A silent dialogue replacement reproduced the voice-free WAV sample for sample. All 111 caption windows matched on every frame. Comparing the caption bands at a common size gave a minimum luma correlation of 0.99488. The first, middle and last pictures of all 74 shots matched their encoded clips with a maximum mean luma difference of 2.88 levels on the 8-bit scale.

Across all 348 solved states the relative charge mass was 1.000. The surface volume ranged from 3,398.49 to 3,401.51 litres, with a peak absolute deviation of 0.04444% from the chosen 3,400-litre volume. [See the measured states](assets/mass-balance.csv) and [the scope of this check](REFERENCES.md#conserving-the-charge).

| File | SHA-256 |
| --- | --- |
| Screening film | `cf15e0dac25c4a6b97f39242b34fd516b977f812eae7e37bc66b1aff0107e3a3` |
| Local master | `806cf22154084dddf28d2462044a50fca0c04f840e62fd58bd388165c622d81e` |
| Local comparison | `8bd47fe023e181da59025e7bd20e9ca6e106076c91b995aae5d54e61ebec5df9` |
