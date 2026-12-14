# East Quay localized releases

[Start here](Start%20here.html) combines the six releases for each language. Select a language and a film or Short to get its title, description, thumbnail, SRT, YouTube link and local files. The [site map of video IDs](../scripts/i18n/youtube.json) is shared by the kit and the website. Only add an ID after Studio has confirmed its visibility. The English entries refer to the original uploads.

## What is in a release

- A language folder under `youtube/media/localized` contains six MP4s and three Blender project copies. Open a copy in Blender 5.3 to review the 16∶9 and 9∶16 timelines. The original production scene contains the 3D assets with the translated prop textures packed into the copy. The two additional scenes reference the finished pictures and the original local dubs. Caption markers point to the corresponding SRT text blocks.
- Each localized master has one stereo 48 kHz AAC track and matching open captions. The source mixes in `youtube/media/<cut>` are copied without re-encoding. Speech generation is outside this build.
- The [chart catalog](graphics.json) provides translated titles, overlays, credits and chart labels. Source measurement identifiers, author names, DOI strings and bibliographic titles remain identifiable. The physical screen and prop lettering comes from [local_screens.cjs](local_screens.cjs).
- [Thumbnails](thumbnails/) contain translated artwork and contact sheets. The website uses smaller WebP copies. The published page keeps the video behind a click-to-play poster. It requests a translated subtitle track only when falling back to an English picture.
- The local media directory is ignored by Git. Keep the directory structure intact when moving a project. The scripts, website downloads and artwork are versioned.

## Rebuild from the production workspace

Use the Blender production environment, the original clean Cycles frame caches and editors, the existing dubs and matching SRTs. The Node scripts require the project's canvas package, Sharp and the production fonts. Set `NODE_PATH` to the installed modules and `FFMPEG` to an FFmpeg executable. Run from the repository root. The following commands show a German rebuild in an empty output folder.

```sh
python=films/blender/three-points/work/env/bin/python
blender=/Applications/Blender.app/Contents/MacOS/Blender
node youtube/local_screens.cjs de
for project in films/blender/*/*.blend
do
  "$blender" -b "$project" --python-exit-code 1 -P youtube/local_blender.py -- de
done
for cut in 1 2 3 4 5 6
do
  "$python" -B youtube/local_plates.py "$cut"
  "$python" -B youtube/local_batch.py "$cut" --languages de --finish
done
node youtube/thumbnails.cjs de
for project in films/blender/*/*.blend
do
  "$blender" -b "$project" --python-exit-code 1 -P youtube/local_project.py -- de
done
```

The plate cache can be shared across languages. It uses about 149 GiB for all six cuts. The render queue reuses existing sets and complete pictures. For a changed shot, move its old rendered insert, edit folder and finished MP4 aside before rebuilding. Set `METAL_ENCODE=1` for hardware encoding on a compatible Mac. The default encoder is libx264.

After building all eight languages, run `python -B youtube/check_localized.py` with the production Python interpreter. This decodes all 274,176 video frames, checks the caption card text and timing against the SRT, tests the brightness of the expected glyphs during every cue, compares AAC packet digests, and checks cover dimensions. Review the shot sheets in each language's `edit/<cut>/proof.jpg` for layout and terminology.

After changing a release ID, rerun `python -B youtube/catalog.py` and `python -B scripts/build_lessons.py`. Check the pages using the [site tests](../README.md#checking-visual-changes). Unlisted videos can be watched and shared by anyone who opens the website.
