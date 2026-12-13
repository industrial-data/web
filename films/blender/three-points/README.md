# Three Points · Blender edition

**East Quay I · English · 24 fps** · [Continue with Ten High and The Fourth Point](../README.md)

[Watch the Short · 1:57](Three%20Points%20-%20Short.mp4) · [Watch widescreen · 4:40](Three%20Points%20-%20Blender.mp4)

**Doblaje y subtítulos en español de España** · [Película](es/Tres%20puntos%20menos%20-%20Blender.mp4) · [Short](es/Tres%20puntos%20menos%20-%20Short.mp4) · [Proyecto, guiones y pistas separadas](es/README.md) · [Reparto de la serie](../reparto-es/README.md)

[Open the comparison](compare.html) · [Visual references and engineering checks](REFERENCES.md) · [Open the editable project](Three%20Points.blend) · [Inspect a 32-sample Cycles still](assets/elena-cycles.jpg)

Open `compare.html` in a browser from this checkout. Choose **Short** for the vertical edit or **Widescreen** for the full film. The default view plays the [original](../../three-points/watch/widescreen.mp4) and the alternate film together, with one soundtrack. Press Space to play or pause and the left and right arrows to step one frame. In widescreen, select **Art + Blender** to see a related panel from the [five original storyboards](../../three-points/art/README.md). Select the artwork to inspect the whole board.

## Motion review

Use the linked MP4s above or `compare.html` to review the current transitions. The two comparison reels below document earlier camera passes.

- [Short side by side](review/Short%20-%20Three.js%20and%20Blender.mp4) pairs the original Three.js Short on the left with the portrait Cycles edit on the right.
- [Camera comparison](review/Widescreen%20-%20camera%20comparison.mp4) pairs the earlier Blender pass on the left with the revision on the right. Watch the tower at 00:17, service road at 00:32 and stair rails at 00:49. The earlier edit filled gaps using optical flow. Consecutive renders keep thin occluding edges intact in the revision.

## Short

[![Elena on the radio, Tom, the sight glass, pressure replay and sunrise in the vertical film](assets/short-review.jpg)](Three%20Points%20-%20Short.mp4)

The [English Short](../../three-points/watch/short.mp4) has its own dialogue and edit. Its 35 cuts determine the portrait framing. See [the take list](conform.py) for the corresponding widescreen camera and frame offset. Check the call at 00:02, the exchange at 00:34, the sight glass at 00:56, the pressure reading at 01:00 and the gallery at 01:25. Both films use the same characters, objects, lighting rigs and animation.

[![The four regions beneath the tree, red errors on Wait, partial dependence, two-input comparison and forecast](assets/short-model-review.jpg)](assets/short-model-review.jpg)

At 00:46 the tree shares the screen with the four partitions. At 00:50.815 Elena says “Wait.” The 16 large residuals turn red before the bass hit at 00:51.202. The zoom then isolates the two low-flow samples. At 01:01 three partial-dependence plots appear under the network. The next two shots show the two-input surface and the three-input forecast at stable pressure. The [portrait editor](short-charts.cjs) uses the [same fitted models](#model-graphics) as the full film.

In Blender choose **Three Points • Short review** and use **Render Image** or the Video Sequencer preview. This scene opens on the sweet spot at frame 1201 (00:50). Both strips link to the adjacent `Three Points - Short.mp4` for the portrait picture and its own English mix. To refresh the five chart shots with a complete camera and cut cache, run `bash build.sh short 17 18 21 22 23`, `bash build.sh short --join` and `bash build.sh verify-short`.

## Widescreen

| Time | What to compare |
| --- | --- |
| 00:01 | Blue-hour skyline, distillation tower, steam and reflected light |
| 00:06 | Elena's hard hat, glasses and helmet-mounted ear cups in the opening radio call |
| 00:37 | Tom’s gray hair, temple taper and beard |
| 01:53 | Both engineers turning toward each other in the control room |
| 02:15–02:28 | The four partitions form next to the tree. Each color links a flow and temperature region to its mean yield. |
| 02:28–02:43 | The middle band stays lit beside Tom. On “Wait,” 16 large errors turn red before the plot zooms into the December and March samples. |
| 02:49–02:54 | Sight glass and moving liquid surface, followed by synchronized analog and digital readings |
| 03:00–03:10 | Tom asks how to model a dynamic system when the tree sees only a snapshot. Elena proposes adding the size of the pressure change to a small neural network. |
| 03:05–03:15 | The network appears beside three partial-dependence curves, then the flow and temperature contours for the two-input comparison. |
| 03:23–03:28 | The three-input forecast marks the trial conditions on the stable-pressure surface. |
| 03:58 | Friday's lab result on the monitors |
| 04:15–04:31 | Elena and Tom on the gallery, then the full column and sunrise at 04:24 |
| 04:31–04:40 | The closing card credits the two papers and Kevin Dunn for the [OpenMV.net distillation column data](https://openmv.net/info/distillation-tower). |

[![The Three.js and Blender renders of Elena at the same time in the English film](assets/comparison.jpg)](compare.html)

[![Tom, Elena, the sight glass and the morning gallery](assets/review.jpg)](REFERENCES.md)

### Model graphics

[![The tree beside its four partitions, errors on Wait, partial dependence and the yield surface](assets/model-review.jpg)](assets/model-review.jpg)

In `Three Points.blend`, choose **Three Points • Picture review** and use **Render Image** or the Video Sequencer preview. The review starts at frame 3505 (02:26). Channel 6 links the picture from the adjacent `Three Points - Blender.mp4`. Channels 1–5 use the same packed sounds as the camera scene. Keep the two files together. **Three Points • East Quay** still renders clean camera frames.

[The chart editor](model-charts.cjs) uses all 253 positions and constructed yields from the [film data](../../three-points/source/graph/res.json). [The fitting script](fit_models.py) checks those arrays against the [workbook](../../three-points/research/distillation_tower_noise_paper.xlsx). It applies the film's [metric splits](../../../scripts/column_units.py) before rounding labels. Each residual is the sample yield minus its leaf mean. The red cutoff of 1.8 yield points is twice the scaled median absolute deviation of the residuals, rounded to one decimal. It is a display choice. The December sample misses by −1.89 points and the March sample by +1.12. Their 3.01-point gap compares the two yields.

The [two fitted networks](assets/yield-models.json) follow the [original time split and model settings](../../three-points/research/check_case.py). Each partial-dependence curve averages predictions over the other inputs in the 176 training rows. The pressure axis shows signed changes in workbook units. The network receives the magnitude, so the two sides mirror each other. In both maps the dots show sample locations, color shows predicted yield, and white traces 70%. Shading stops at the convex hull of training locations. The forecast holds pressure-change magnitude at 0.13. See [local fit precision](REFERENCES.md#cross-check-against-the-teaching-case).

The model file is included. To reproduce it, run `python -B fit_models.py` in an environment with the [research dependencies](../../three-points/research/requirements.txt). With the existing camera cache and other finished cuts, rebuild just the affected shots with `bash build.sh edit 28 29 30 31 32 33 39 40 43`, then `bash build.sh edit --join`, `bash build.sh release` and `bash build.sh verify`.

## What stayed fixed

The English [film and script](../../three-points/README.md) at repository revision `e009ad6` define the picture edit. The [English soundtrack](../../three-points/README.md#english-soundtrack-and-dubbing) uses ElevenLabs for the three voices, instrumental score, scene effects and bass hit after “Wait.” Both cuts retain the existing jaw animation and camera moves. The widescreen build uses the current dialogue, caption timings and closing card for shots 38, 39 and 58. The original boards cover an earlier 2:59 cut, so they guide framing, wardrobe, materials and light. The 4:40 film determines the shot order and timing. All animated sets and people are 3D geometry. The reference panels appear only in the comparison player.

Elena and Tom have until Friday to recover three points of yield. The [engineering notes](../../three-points/research/Research-notes.txt) explain why the noise signal gives them a comparison for 23 measured signals across 253 samples, and why two similar samples send them back to the pressure history. The teaching case uses a constructed yield. The sparse pressure observations leave gaps. The model forecasts 70.7% and the scripted trial returns 70.4%. Instrument motion illustrates the story and does not reconstruct the missing plant history.

Each MP4 carries the corresponding English AAC stream, source metadata and any original chapters. The editor retains the original English captions, titles and cut times. Each set of model graphics follows its own dialogue cues. The PT 701 digits follow the needle through the illustrated 8.02% drop. Font rendering varies. This Mac uses local Roboto, DIN Condensed and Courier New substitutes. The original web player and all Three.js editions remain independent of this folder.

## What Blender renders

- `cast.py` adapts the project's existing MakeHuman faces with subdivision, UV skin detail, eyes, brows, strand hair and stubble. The engineers are stylized upper-body models staged for these camera angles. Gaze, blinks, breathing and head turns are animated. Speech uses the recorded energy within each speaker's lines to animate the jaw. It approximates articulation without phoneme tracking.
- `plant.py` and `process.py` build the yard, switchback access structure, overhead line, condenser, reflux receiver and pump, feed and reboiler loop. `room.py` stages the console, cards and lab. `deck.py` adds the final conversation against the sunrise. A procedural volume moves through the yard.
- `gauge.py` builds the shell, observation port and needle with an animated digital field. `fluid.py` integrates 340 bubbles and drives a wet, rippling surface with their release impulses. See [visual references, assumptions and limits](REFERENCES.md) for the distinction between the motion model and the teaching data.
- `Three Points.blend` has the animated camera, 59 timeline markers, 1,461 objects and packed textures. The Video Sequencer has five packed 48 kHz stereo strips starting at frame 1. Replace only the dialogue on channel 1 for a dub. Channel 2 carries the score, 3 the original plant and radio sounds, 4 the scene effects and 5 the descending bass hit after “Wait.” Mute channel 5 to audition the scene without that hit. The viewport starts on Elena. Use **Render Image** to inspect the lit Cycles picture. The project renders the 1920 × 810 camera area with the sequencer bypassed. The final grade, graphics, captions and letterboxing are applied separately by `finish.py` and `edit.cjs`.

## Camera motion and finishing

The widescreen MP4 is 1920 × 1080. The Short is 1080 × 1920. Titles, charts and captions run at output resolution at 24 fps.

The [transition settings](transitions.cjs) use 12–28 frame dissolves. Dialogue reverses take half a second. Bright inserts and changes of location get more time. At each join the editor uses the last outgoing and first incoming camera exposures to extend the shots under the dissolve. The takes keep their original playback speed. A brief change of focus softens overlapping faces, the apprenticeship card and the lab readout. The trial result starts to appear at the original cue.

The editor draws captions after the dissolve. A dark background stays under consecutive charts, and the Short keeps the sample points and axes visible when the forecast replaces the model comparison. To review, check the card around 00:40 and 04:06 in widescreen and the charts around 00:17, 01:04 and 01:07 in the Short. The English and Spanish edits share these settings.

| Picture | Cycles camera area | Samples | Treatment |
| --- | --- | ---: | --- |
| Widescreen dialogue and control room | 1024 × 432 | 8 | Consecutive frames |
| Widescreen moving yard and gallery shots | 1152 × 486 | 8 | Consecutive frames |
| Widescreen moving instrument close-ups | 1280 × 540 | 12 | Consecutive frames |
| Widescreen inserts and end card | 2112 × 891 | 16 | Gentle push or pull on one high-resolution frame |
| Portrait performances and instrument views | 576 × 1024 | 8–10 | Consecutive frames through a vertical camera |
| Portrait inserts and end card | 1080 × 1920 | 20 | Gentle push or pull on one high-resolution frame |

Widescreen uses 2,962 consecutive Cycles frames across 30 moving shots, 11 still inserts and 18 locked backgrounds for graphics. The Short takes 419 frames directly from the unletterboxed widescreen renders, with 1,009 additional exposures from those scenes through [portrait cameras](portrait.py). Eight stills support the portrait inserts and end card. Five chart shots use fixed backgrounds. Small framing changes on stills are applied to the original plate each time, so lettering and railings stay rigid. Direct crops are softer than the shots rendered through the portrait camera.

The Short keeps its own voice timing. Elena’s two new lines and Tom’s longer explanation drive the original jaw rigs from the Short recording. The pressure replay holds at 100.00 under “Previous sample” before moving to 91.98. The final gallery composition looks toward the early sun. The previous two Blender builds are backed up locally under `work/revision1/` and `work/revision2/`.

## Rebuild locally

The film plays without setup. To rebuild, run these commands from this folder. The reference machine uses Blender 5.3.1 with Metal, Python 3.12 and Node.js with native canvas support. Use `BLENDER`, `PYTHON` and `NODE` to select other executables. Setup needs Git access to the pinned revision and npm if the sibling production dependencies are absent. It stages the pinned picture source, the current English MP4s from `../../three-points/watch/`, the isolated Python environment and caches under ignored `work/`. The scene builder reads the [five source stems](../../three-points/soundtrack/widescreen/) directly.

```sh
bash build.sh setup
bash build.sh check-scene
bash build.sh verify
bash build.sh verify-short
```

The scene check reopens the project, validates camera continuity, markers and packed files, compares the pointer with the visible digits and tests PPE visibility and the final eyelines. Verification decodes all 6,720 frames, compares timestamps, checks for blank interior frames, verifies the 89 caption windows and compares all 13,126 AAC packet timings, payload digest and chapter boundaries with the English original. The Short check decodes 2,808 frames and tests the timing of the 55 caption windows, all 5,486 AAC packets, the title and the source credit. The checks regenerate player thumbnails, `work/all-shots.jpg` and `work/short-shots.jpg`.

### Build through Blender MCP

The project was assembled in a fresh Blender session through [MCP for Blender 2.5.2](https://github.com/ahujasid/mcp-for-blender/tree/7bb410676253997ff174edc08a460f7e49baeeea). The add-on is registered only for this process. The Python MCP client uses stdio and connects to the add-on on loopback port 19876. Only run it on a trusted machine. The bridge can execute Python in Blender.

```sh
bash build.sh mcp-setup
bash build.sh connect
```

In a second terminal in this folder, run the following. **Build replaces the local alternate project.** Save any hand edits to a separate file first. The last command disconnects the bridge and leaves Blender open.

```sh
bash build.sh check
bash build.sh build
bash build.sh stop
```

For unattended assembly, `bash build.sh project` invokes the same scene builder in a new background process. The original JavaScript film is read by the editing tools. Blender opens the native project.

### Render and finish

To repeat the comparison, run the following. The render builds the four sets independently from source. Blender skips cached images. For a fresh revision move `work/frames`, `work/plates`, `work/portrait`, `work/clean-cuts` and `work/short-cuts` aside first. These commands replace the two alternate MP4s here.

```sh
bash build.sh render
bash build.sh plates
bash build.sh portrait
bash build.sh check-takes
bash build.sh edit
bash build.sh short
bash build.sh release
bash build.sh verify
bash build.sh verify-short
```

The take check inspects each moving shot for repeated images, mismatched sizes and source frames that fall outside the selected take. It reports the largest local picture changes for review.

The two verification commands check frame-to-frame brightness changes around all 58 widescreen and 34 portrait joins, excluding the captions. When a camera's first or last image changes, rebuild the adjacent shot that uses it as well. After changing transition settings, rebuild both sides of each affected join before assembling the MP4s.

To render all 6,720 frames from the **saved project**, including hand edits, use the commands below. Allow extra time and disk space. Start with an empty `work/full` for a new revision. This route uses 32 samples and 1920 × 810 active pixels by default, with no optical flow. A single shot can be tested with `bash build.sh full 1` using the zero-based timeline index for Elena's opening.

```sh
bash build.sh full
FRAMES=full bash build.sh edit
bash build.sh release
bash build.sh verify
```

When the assembled movie exceeds 99 MB, release keeps the higher-bitrate version in `work/Three Points - master.mp4` and creates a smaller screening copy in this folder.

For portable comparisons with a single audio track, run `bash build.sh pair` and `bash build.sh pair-short`. They create `work/Three Points - side by side.mp4` and `work/Three Points - Short side by side.mp4`. Three.js plays on the left and Blender on the right. With the previous Blender film in `work/revision2/`, `work/env/bin/python pair.py --revision` makes a separate camera comparison. Check the tower at 00:17, the service road at 00:32 and the rails at 00:49. Set `LABEL_FONT` to a local TrueType font to override the default macOS label font.

## Asset provenance

The [site credits](../../../credits.html) and [original production notes](../../three-points/README.md) cover the script, recordings, data and character bases. The face UVs and cropped skin maps use [MakeHuman core assets](https://static.makehumancommunity.org/about/license.html) and the [CC0 system asset pack](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html).

The prepared maps and control tracks are included under `assets/`. Only to regenerate those files, place the [base mesh](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/3dobjs/base.obj) at `work/base.obj` and the [asset archive](https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip) at `work/system.zip`. Run `work/env/bin/python prepare.py` after setup. It checks both source hashes. To rebuild the control-room textures with the original atlas painter, run `NODE_PATH="$PWD/work/node_modules" node screens.cjs`. This replaces the two PNG files in `assets/`. Rebuild the scene to repack them.
