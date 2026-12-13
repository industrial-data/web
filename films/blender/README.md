# East Quay in Blender

This branch holds the English Blender editions of Three Points, its Short, Ten High and The Fourth Point, plus Spanish dubs with Spanish subtitles for Three Points and its Short. See the [YouTube package](../../youtube/) for the four upload cuts.

**Español de España** · [Película y Short doblados y subtitulados](three-points/es/README.md) · [Reparto, muestras y criterios para los próximos vídeos](reparto-es/README.md)

[The Fourth Point widescreen](the-fourth-point/The%20Fourth%20Point%20-%20Blender.mp4) · [Blender project](the-fourth-point/The%20Fourth%20Point.blend) · [English soundtrack](the-fourth-point/README.md#english-soundtrack) · [Engineering review](the-fourth-point/REFERENCES.md)

[Ten High widescreen](ten-high/Ten%20High%20-%20Blender.mp4) · [Blender project](ten-high/Ten%20High.blend) · [Separate audio tracks and dialogue replacement](ten-high/README.md#english-soundtrack)

[Three Points widescreen](three-points/Three%20Points%20-%20Blender.mp4) · [Short](three-points/Three%20Points%20-%20Short.mp4) · [Blender project](three-points/Three%20Points.blend) · [Rebuild guide](three-points/README.md) · [Technical references](three-points/REFERENCES.md)

[![English Short, from the radio call through the sight glass and pressure replay to sunrise](three-points/assets/short-review.jpg)](three-points/README.md)

The [archived production](https://github.com/industrial-data/web/tree/codex/archive-threejs/films) contains the retired Three.js renderers, translations and comparison players. Use a full Git checkout for rebuilds. The setup commands extract the original timing references from history under ignored work directories.

## What to preserve

The original English MP4 for each edit supplies the reference clock. Ten High and The Fourth Point each use their own English mix from five linked stems. Keep dialogue, titles, data, charts, citations, credits, cut times and caption windows on their original clocks. The Short has a separate performance and edit. All four timelines run at 24 fps.

| Edit | Duration | Shots | Frames | English captions | Source |
| --- | ---: | ---: | ---: | ---: | --- |
| Three Points | 4:40 | 59 | 6,720 | 89 | [Production](../three-points/README.md) |
| Three Points Short | 1:57 | 35 | 2,808 | 55 | [Vertical edit](../three-points/source/vertical/) |
| Ten High | 6:12 | 74 | 8,928 | 111 | [Shot list](plans/ten-high.csv) · [Production](../ten-high/README.md) |
| The Fourth Point | 6:32 | 103 | 9,408 | 123 | [Shot list](plans/the-fourth-point.csv) · [Production](../the-fourth-point/README.md) |

Film I uses the original revision `e009ad6`. The two sequel plans use the English films at `baeb05b`. [The handoff script](handoff.py) checks their MP4 hashes. Treat a changed hash as a reason to compare the replacement edit, timeline and captions before updating the plan.

## Prepare the sequel editors

From the repository root, run the following. The check and preparation use the Python standard library. The check caches only the original timing references. The third film’s original plan has 122 captions. Its revised Blender edit has 123. Preparation copies editor inputs into this folder's ignored `work/reference/` directory.

```sh
cd films/blender
python3 handoff.py
python3 handoff.py --prepare
```

To test all overlays on a plain background, use the Node dependencies from [Film I setup](three-points/README.md#rebuild-locally). The reference production uses Python 3.12 and Node 24. If setup is already complete, skip the first command.

```sh
(cd three-points && PYTHON=python3.12 bash build.sh setup)
python3 handoff.py --proof
```

The proof command includes preparation. It runs each original English compositor at the middle of every shot. Inspect `work/reference/films/<slug>/work/review/f<frame>.jpg` for text placement, chart coverage and available space for faces. A plain frame is expected when no graphic or caption is active. The script uses `NODE` and `NODE_PATH` when supplied. For font locations see [fonts.cjs](../three-points/source/es/fonts.cjs). Local fonts can go in the staged `work/fonts/` for each film. The proofs test the editor only.

The [Ten High](ten-high/README.md) and [The Fourth Point](the-fourth-point/README.md) production folders each have an ignored `work/` directory for temporary scenes, simulations, JPEG sequences, masters and comparison exports. Keep source, prepared assets, review stills, packed project and finished screening MP4 together. The website publishes from the root of `main`.

### Read the shot lists

- `shot` is the zero-based row in the film's timeline. Use it as the unique shot ID. A take name can recur with a different in-point, overlay or dialogue.
- `edit_in_0` is included and `edit_out_exclusive_0` is excluded. Both Blender columns are **one-based and inclusive**. One Blender frame maps to one output frame. The first Blender frame goes to compositor index 0.
- `take_offset_frames` advances the source take when reusing an existing animation or cache. Apply this offset once. A freshly animated shot on the global Blender timeline already begins at its intended in-point. Never move the final audio or captions by this amount.
- `speakers` comes from the recorded [dialogue intervals](../../scripts/i18n/timeline.json). A is Maya, E is Elena, L is Leo, M is Ruth and T is Tom. These are audible speakers, including off-camera lines. `caption_ids_1` points to the one-based English SRT cue numbers. The two sets of timings differ because captions have reading time.
- Regenerate the tracked plans with `python3 handoff.py --write` after reviewing any source change. Keep creative notes separate so regeneration cannot erase them.

**Worked cut.** Ten High shot 15, `flow-final`, uses output frames 1572 through 1679, Blender frames 1573 through 1680 and 108 pictures. Its in-point on the source take is frame 85 at zero-based indexing. The receiver overlay follows the output clock. Three more shots use source offsets, with 48 frames on shot 37, 94 on shot 39 and 60 on shot 64.

## How Film I was made

| Stage | Reuse | Change for the sequels |
| --- | --- | --- |
| Scene assembly | [Blender MCP connection](three-points/connect.py), [guarded client](three-points/session.py), [scene builder](three-points/film.py) | Set a new production root, source timeline, units, duration, markers and packed English mix. Use the [connection procedure](three-points/README.md#build-through-blender-mcp) in a fresh Blender session. |
| Materials and sets | [Mesh and lighting helpers](three-points/stage.py), [yard](three-points/plant.py), [pipework](three-points/process.py), [room](three-points/room.py), [quay](three-points/deck.py) | Retain metre units, Z up, material scale and seeded variation. Replace shot numbers, set offsets, camera paths, display textures and day/night cues. |
| Cast | [Faces, hair, clothing and PPE](three-points/cast.py), [asset preparation](three-points/prepare.py) | Separate speaker ID from the mesh choice. Film I hard-codes E and T. Prepare distinct rigs and voice tracks for A, M and L. Keep Tom's gray temple hair against his ears and check it in profile. |
| Process motion | [Sight glass and pressure](three-points/gauge.py), [liquid and bubbles](three-points/fluid.py) | Use the mechanism appropriate to the new equipment. Keep observed values, fitted results and illustrative motion distinct in the notes. |
| Cameras | [Shot assembly](three-points/conform.py), [Cycles render](three-points/render.py), [portrait cameras](three-points/portrait.py) | Use a fresh shot map and cache. Give each moving take the full frame count. Check camera rotation continuity within the shot and cut directly to the next angle. |
| Finish | [Grade and audio remux](three-points/finish.py), [verification](three-points/verify.py), [motion check](three-points/check_takes.py) | Use each sequel’s own compositor, MP4, scene IDs, dimensions, duration and expected captions. Film I’s adapter, checksums and frame counts are specific to its edit. |

Blender opens native projects and Python scene builders. The retained timelines, screen artwork and datasets define the staging and measurements. Recreate geometry and keyframes in Blender, then send clean renders to the existing graphics editor. The saved Film I project has packed audio and textures. The final grade, mattes, charts and captions happen after Cycles rendering.

### Decisions that mattered in review

1. **Prove a small sequence first.** Render first, middle and last pictures of the dialogue reverse, process close-up and final wide. Then review a short consecutive run at speed, including the cut on either side. Check lip timing, gaze, gloved hands, contact with props, hair against the helmet and outdoor helmet, glasses and ear protection. The original Film I faces and torsos were designed for specific views. Build the missing anatomy and contact poses before showing a new angle.
2. **Preserve real camera motion.** The earlier sparse-frame pass softened rails, stairs and hair during movement. Film I now renders every moving frame. Hard cuts use adjacent frame numbers. Keep Euler angles continuous inside each take. Small pushes on printed inserts can use one oversampled plate. Keep a locked background under a full-screen animated chart where appropriate. Avoid optical flow between take frames.
3. **Make the industrial action readable.** Check the plant layout against the flow path, then verify spacing, access, supports, nozzles, wall thickness and sightlines from each camera. The [Film I references](three-points/REFERENCES.md) show how to record sources, assumptions and unresolved details. Keep source links and original work in Git. Illustrative geometry and motion have no engineering validation.
4. **Drive related displays from one value.** The Film I needle and LCD share the same pressure curve. [Scene checks](three-points/check_scene.py) decode the visible digits and compare them with the mechanical angle on all 402 instrument frames. Test both endpoints and the moving interval on any new gauge.
5. **Lock sound before posing.** Use staged `work/dialogue.json` for the speaker windows and the original decoded mix for approximate jaw energy. At 48 kHz and 24 fps there are 2,000 samples per channel per frame. Use staged `work/cues.json` for captions. For Ten High, run `bash build.sh audio --apply` in `ten-high/` to change the soundtrack without re-encoding the picture.

## Final cuts

Use the [Ten High build guide](ten-high/README.md) for the dryer simulation, animated cast and five audio stems. The [Fourth Point guide](the-fourth-point/README.md) documents the revised coating study, dialogue and last ferry scene. The [pilot data](the-fourth-point/assets/pilot.csv) distinguish the fictional trials from the underlying paper.

The [YouTube package](../../youtube/README.md) uses the final mix of each cut. The captioned screening exports stay with their respective Blender projects. Keep the clean picture layers, audio and project files together.
