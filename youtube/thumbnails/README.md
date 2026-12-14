# East Quay thumbnails

These six covers use stills from the Blender productions, the [channel mark](../channel/watermark.png) and English lettering. The translated covers retain the same framing and channel mark. The artwork contains no generated illustrations.

![Three landscape films above their three portrait Shorts](preview.jpg)

## What goes on each upload

Use the individual JPGs below. The preview is a contact sheet. Studio showed the saved custom thumbnails on all ten existing uploads after reloading their editors on 14 December 2026.

| Cut and JPG | Thumbnail text | Original visibility before the [release pause](../README.md#video-releases) |
| --- | --- | --- |
| [01 · Three Points](01-three-points.jpg) | HIT 70%<br>OR SHUT DOWN | Public film |
| [02 · Ten High](02-ten-high.jpg) | 71 BATCHES.<br>1 MISSING INPUT. | Public film |
| [03 · The Fourth Point](03-the-fourth-point.jpg) | 40,000 LITRES<br>AT STAKE | Public film |
| [04 · Three Points Short](04-three-points-short.jpg) | IT MEASURES<br>NOTHING. | Public Short |
| [05 · Ten High Short](05-ten-high-short.jpg) | 5.28% SOLVENT<br>SHIP OR HOLD? | Unlisted English, Spanish and French Shorts |
| [06 · The Fourth Point Short](06-the-fourth-point-short.jpg) | 3 TRIES.<br>3 MISSES. | Unlisted English, Spanish and French Shorts |

## Localized sets

The release kit uses the cover in the matching language folder for each of the six cuts. Compare [Spanish](es/preview.jpg), [French](fr/preview.jpg), [Italian](it/preview.jpg), [Brazilian Portuguese](pt-br/preview.jpg), [Japanese](ja/preview.jpg), [Simplified Chinese](zh/preview.jpg), [Hindi](hi/preview.jpg) and [German](de/preview.jpg).

[Cover copy](../cover_lines.json) contains the two lines for each image. Run `node youtube/thumbnails.cjs de` with the localized Blender inserts available to regenerate the German JPEGs and website WebPs. Omit the language only when rebuilding the original English covers.

## Where the hooks come from

- **Three Points** · [The film](../films/01-three-points/three-points.en.srt) sets a break-even yield of 70% at 0:29–0:35. The [Short](../films/04-three-points-short/three-points-short.en.srt) asks why an engineer would invent a sensor. Elena uses random numbers as a benchmark for the real sensors.
- **Ten High** · The [71 lab results](../artwork/dryer-batches.csv) include **5.28% residual solvent** for batch 71. The missing input is the amount of solvent entering the dryer, as Tom and Elena explain at 3:51–3:57 in [the film](../films/02-ten-high/ten-high.en.srt). The [Short](../films/05-ten-high-short/ten-high-short.en.srt) puts a truck at the gate and asks for a decision.
- **The Fourth Point** · The production tank holds 40,000 litres, as Maya explains at 0:35 in [the film](../films/03-the-fourth-point/the-fourth-point.en.srt). The first three simulated scores are 0.63, 0.80 and 0.63. All fall below the 0.90 target in [the Short](../films/06-the-fourth-point-short/the-fourth-point-short.en.srt) at 0:43–0:56. The thumbnail leaves the fourth result open.

## Rebuild the covers

The [renderer](../thumbnails.cjs) reads clean JPG frames from `films/blender/<film>/work/frames/view-NNNN.jpg` and seeks into the matching English MP4s in `youtube/media/upload/`. Times below are in seconds from the start of the named video. Both source directories are local production files. The finished JPGs work without those files.

| Cover | Character | Second image |
| --- | --- | --- |
| 01 | Elena, Three Points frame 0105 | Tower, Three Points frame 0009 |
| 02 | Tom, film 02 at 225.7 s | Retained samples, film 02 at 24.5 s |
| 03 | Leo, film 03 at 257.2 s | Sample rack, The Fourth Point frame 3504 |
| 04 | Elena, Three Points frame 0105 | Noise trace, Short 04 at 37.5 s |
| 05 | Maya, film 02 at 228.8 s | Agitator cutaway, film 02 at 266 s |
| 06 | Ruth, film 03 at 274 s | Sample rack, The Fourth Point frame 3504 |

Run from the repository root with DIN Condensed installed and FFmpeg on the path, or set `FFMPEG` to the executable. The release used Node 24, `@napi-rs/canvas` 0.1.100 and `sharp` 0.35.5. The final command refreshes the [offline kit](../Start%20here.html) using the [Blender Python environment](../../films/blender/three-points/README.md#rebuild-locally).

```sh
npm install --prefix youtube/media/cover-tools --no-save @napi-rs/canvas@0.1.100 sharp@0.35.5
NODE_PATH="$PWD/youtube/media/cover-tools/node_modules" node youtube/thumbnails.cjs
python3 -B youtube/catalog.py
```

The renderer writes 3840 × 2160 film covers, 2160 × 3840 Short covers and the preview. Check the lettering and crops at small size. To replace a cover in Studio, open the matching video's details, choose **Thumbnail → Options → Change** or **Upload file**, select the individual JPG and save. Reload the details page to check the selected image and visibility. Rebuilding the files locally leaves YouTube unchanged.
