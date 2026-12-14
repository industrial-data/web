# Industrial Data · YouTube kit

Open [Start here.html](Start%20here.html) in a browser. Select a language and one of the six cuts to copy the title or description and download its files. The [current thumbnails](thumbnails/) include six covers per language. See the [localized release workflow](LOCALIZATION.md). The kit works offline and does not post to YouTube.

## Channel profile

Open [YouTube Studio](https://studio.youtube.com/) and go to **Customization → Profile**. The [profile sheet](channel/profile.txt) has the name, handle, description and four project links in order. Use **Industrial Data** in every language and keep [@Industrial_Data](https://www.youtube.com/@Industrial_Data). Use the channel URL YouTube assigned. Leave pronouns and email blank. The site does not list a dedicated business inbox.

| Field | File | How to use it |
| --- | --- | --- |
| Banner | [East Quay](channel/banner.jpg) | Upload the full 2560 × 1440 JPG. Orange marks the last 10 of 71 dryer batches. |
| Alternate banner | [Temperature histories](channel/temperature.png) | For a darker look, upload this 2560 × 1440 PNG instead. Orange follows batch 71. |
| Picture | [Profile](channel/profile.png) | Center the 1024 × 1024 PNG in the circle at its original scale. |
| Video watermark | [Watermark](channel/watermark.png) | Try **End of video** with the transparent 512 × 512 PNG. Check the credits in the player. |
| Description | [English](channel/description.en.txt) | Paste the text. Use **Add language** for each of the other eight description files. |

Use the [crop preview](preview.jpg) for review. Each banner has its own full-size upload file. The SVG sources in `artwork` include the original site mark, the adapted profile and watermark, and both banner designs. The East Quay SVG embeds the illustration. The chart and lettering are vector paths. For exact device cropping, check the preview in Studio. See [YouTube branding guidance](https://support.google.com/youtube/answer/10456525?hl=en) and [profile translations](https://support.google.com/youtube/answer/2657964?hl=en).

## Video releases

On 14 December 2026 we paused the sequels for a staggered release. Studio confirmed **Private** for all 18 sequel films and 25 sequel Shorts, including seven earlier copies. The English *Three Points* film and Short stayed public, with eight unlisted dubs of each available through the site. For the next release, match the film and Short by [video ID](../scripts/i18n/youtube.json) and follow the [website release steps](../README.md#releasing-the-next-film). Older copies can have identical titles.

| Order | Cut | Length | Files |
| --- | --- | --- | --- |
| 1 | [Three Points](https://youtu.be/0MdOL_DLfm8) | 4:40 | [Thumbnail](thumbnails/01-three-points.jpg) · [Copy and captions](films/01-three-points/) |
| 2 | [Ten High](https://youtu.be/6xpbuyHKff4) | 6:12 | [Thumbnail](thumbnails/02-ten-high.jpg) · [Copy and captions](films/02-ten-high/) |
| 3 | [The Fourth Point](https://youtu.be/B-MKXgt9Lk4) | 6:32 | [Thumbnail](thumbnails/03-the-fourth-point.jpg) · [Copy and captions](films/03-the-fourth-point/) |
| Short | [Three Points](https://youtu.be/fZZQzoCFvi4) | 1:57 | [Thumbnail](thumbnails/04-three-points-short.jpg) · [Copy and captions](films/04-three-points-short/) |

The original English **Ten High** keeps its existing picture. Ruth confirms that the truck leaves empty and the order is lost. Tom explains how correcting a problem upstream could avoid extra drying. The [film](films/02-ten-high/) changes two lines at 4:43 and 5:23. The [unlisted Short](films/05-ten-high-short/) uses a shorter ending at 2:01 and 2:04. Both have revised audio and captions in nine languages. Keep the unlisted links in the local upload log.

The [playlist copy](channel/playlist.txt) covers the three films. Feature the first film for new viewers. Link the vertical Short to the full first film. Its story overlaps the first film, so keep it outside the trilogy playlist.

Each `films` folder groups the matching files by language code. Read the first line of the TXT as the title and the rest as the description. The widescreen descriptions include [chapter times](https://support.google.com/youtube/answer/9884579?hl=en). Caption files use [plain UTF-8 SRT](https://support.google.com/youtube/answer/2734698?hl=en). Use the [matching thumbnail set](thumbnails/README.md) for each language. The older localized JPGs under `films/` remain available for reference.

- `en` English original, `es` Spanish, `fr` French, `it` Italian, `pt-br` Brazilian Portuguese, `ja` Japanese, `zh` Mandarin with Simplified Chinese text, `hi` Hindi and `de` German. Each edition has its own website pages, art and research links.

## Earlier sequel Shorts and source mixes

| Short | Runtime | Frames | Captions and copy |
| --- | --- | --- | --- |
| Ten High | 2:08 | 3,072 | [Thumbnail](thumbnails/05-ten-high-short.jpg) · [Nine languages](films/05-ten-high-short/) |
| The Fourth Point | 2:19 | 3,336 | [Thumbnail](thumbnails/06-the-fourth-point-short.jpg) · [Nine languages](films/06-the-fourth-point-short/) |

An earlier release included six unlisted sequel Shorts. Each film had an English upload with nine caption tracks plus separate Spanish and French uploads with matching captions. The English Ten High Short also carries the eight alternate audio tracks. The twelve remaining standalone exports are local. The [thumbnail guide](thumbnails/README.md) records the covers verified in Studio and which files to reuse for the remaining dubs.

The original English versions use one picture at 1080 × 1920 and 24 fps. [The portrait edit](portrait_edit.py) reframes the clean Blender takes and redraws charts from the 71 recorded dryer batches and the simulated coating trials. [The edit list](shorts.py) applies the same cuts to each language, keeps complete dialogue takes, and crossfades the original score. Use each TXT file’s first line as the title and the remaining paragraphs as the description.

The local `media/upload/` masters have English audio. In each Short’s `media/` folder the multilingual MP4 contains all nine selectable soundtracks and caption sets. Each MP4 in `media/dubbed-shorts/` pairs one dub with a stream copy of the English picture. Match its language suffix to the SRT in the corresponding release folder. Keep unlisted links in the local `media/shorts-uploads.csv` log.

To rebuild, use the [Blender environment](../films/blender/three-points/README.md#rebuild-locally) with the two sequels’ clean frame caches, Film I’s staged original timelines, the full-film dubbing FLACs and cue CSVs from `mix.py`, and the Roboto fonts in `/Library/Fonts/`. Run from the repository root. Add `2` or `3` after a step to select one film.

```sh
python3 -B youtube/shorts.py audio
python3 -B youtube/shorts.py proof
python3 -B youtube/shorts.py video
python3 -B youtube/shorts.py verify
python3 -B youtube/shorts.py bundle
python3 -B youtube/shorts.py dubs
```

## Original Blender release

The three films and the Three Points Short were **public** in Studio on 14 December 2026. Each has nine published subtitle languages. The local masters in `media/upload/` have English audio and charts, with selectable captions. The films are 1920 × 1080 and the Short is 1080 × 1920. All run at 24 fps. The matching UTF-8 SRTs are in `films/<cut>/`, including English. The audio-only M4As in `media/<cut>/` combine character dialogue with the existing music, ambience and effects. For [multi-language audio](https://support.google.com/youtube/answer/13338784?hl=en), choose the language in Studio and publish the matching M4A under Audio. The site uses the same video ID across languages.

### Local rebuild

Run these commands from the repository root with the Python environment described in [the Blender guide](../films/blender/three-points/README.md#rebuild-locally). Keep the generated media directory outside version control.

1. `python3 -B youtube/prepare.py` builds four picture masters from the Blender cuts and extracts the two finished Spanish mixes. It prefers the higher-bitrate masters in the edit caches after checking audio identity. The Short uses the clean picture layer and English AAC. The films restore the empty area below the active picture.
2. `python3 -B youtube/dialogue.py` groups translated cues by character, preserving the original cast and the Spanish voice selections. Each prompt in `media/jobs.json` corresponds to one ElevenLabs take in `media/takes/<key>.mp3`. Use the specified model for each batch. Multilingual v2 takes use SSML breaks. Japanese multi-line takes use v4 with paired long pauses. German uses the English cue times, with roles from the edit lists and English captions. The script spells out fractional digits for the actors. Reuse existing takes for unchanged prompts.
3. `python3 -B youtube/mix.py --check` audits the recorded takes. `python3 -B youtube/mix.py` aligns the dialogue and mixes the four non-dialogue stems from each film. The CSV beside each mix records the edits in samples at 48 kHz. A language or single cut can be rebuilt with `--language` and `--cut`.
4. `python3 -B youtube/verify.py --video` checks every frame. Run `python3 -B youtube/verify.py --complete` to validate all subtitles, durations and mixes. Run `python3 -B youtube/catalog.py` to refresh the offline dashboard after changing metadata or captions.

The animated stories use synthetic voices, music and effects from ElevenLabs. Review [YouTube’s disclosure guidance](https://support.google.com/youtube/answer/14328491?hl=en) when uploading.

## Artwork and research credits

The four-bar logo follows Industrial Data’s navigation mark. The East Quay illustration used the built-in image generator and the [saved prompt](artwork/illustration-prompt.txt). The numerical layers were drawn from the data in the site’s `scripts/figure_data/home.json` and `noise-film.json`.

- The East Quay banner shows the final solvent concentration for [71 dryer batches](artwork/dryer-batches.csv). Points are in batch order. Orange marks the ten batches labelled high in the dataset. The line connects successive assays as a visual guide. The temperature banner shows minutes 13–141 of the runs, with one curve per batch on a common elapsed-minute scale. The points on batch 71 mark five-minute intervals. The dryer records come from [Predictor Explainer](https://github.com/industrial-data/predictor-explainer/blob/3a67b66a9a7b4bf869d0aa6edf544d0ed090cce6/data/dryer_dataset_imanol_et_al_2022.csv) © 2022 industrial-data, [BSD 3-Clause](artwork/predictor-explainer.txt). See [Arzac-Garmendia et al.](https://arxiv.org/abs/2209.09660) and [García-Muñoz et al.](https://doi.org/10.1021/ie0300023).
- The [current thumbnails](thumbnails/) use the Blender productions. The earlier localized covers in `films/` paired frames with study traces. The first film and Short used the first 30 constructed distillation yields in sample order. Ten High used all 71 final solvent concentrations. The Fourth Point used the first 12 objective values from the archived optimization example, separate from the fictional four-trial pilot. Each trace used its own vertical scale.
- The distillation and optimization plots redraw selected values from [All you need is noise](https://github.com/industrial-data/all-you-need-is-noise/tree/0ec78fd4aa2c0cab0c202f1211190cb835c24a40) © 2026 Mattia Vallerio, Ehecatl Antonio del Rio Chanona and Francisco J. Navarro-Brull, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Paper](https://doi.org/10.1016/j.dche.2026.100290) · [Site credits](https://industrialdata.org/credits.html).
- The films and captions come from the Industrial Data [Three Points](https://industrialdata.org/films/three-points/), [Ten High](https://industrialdata.org/films/ten-high/) and [The Fourth Point](https://industrialdata.org/films/the-fourth-point/) productions. The Spanish first film and Short use the timed Blender SRTs. The third film uses the revised pilot and ferry dialogue in all nine languages. WebVTT positioning was removed for YouTube.
