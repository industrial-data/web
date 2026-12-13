# Industrial Data · YouTube kit

Open [Start here.html](Start%20here.html) in a browser. Select a language for the channel profile and all four uploads. The buttons copy individual fields, and the download links open the corresponding files. No login, installation or internet connection is needed to use the kit. Nothing in it posts to YouTube.

## Channel profile

Open [YouTube Studio](https://studio.youtube.com/) and go to **Customization → Profile**. The [profile sheet](channel/profile.txt) has the name, handle, description and four project links in order. Use **Industrial Data** in every language and keep [@Industrial_Data](https://www.youtube.com/@Industrial_Data). Use the channel URL YouTube assigned. Leave pronouns and email blank. The site does not list a dedicated business inbox.

| Field | File | How to use it |
| --- | --- | --- |
| Banner | [East Quay](channel/banner.jpg) | Upload the full 2560 × 1440 JPG. Orange marks the last 10 of 71 dryer batches. |
| Alternate banner | [Temperature histories](channel/temperature.png) | For a darker look, upload this 2560 × 1440 PNG instead. Orange follows batch 71. |
| Picture | [Profile](channel/profile.png) | Center the 1024 × 1024 PNG in the circle at its original scale. |
| Video watermark | [Watermark](channel/watermark.png) | Try **End of video** with the transparent 512 × 512 PNG. Check the credits in the player. |
| Description | [English](channel/description.en.txt) | Paste the text. Use **Add language** for each of the other seven description files. |

Use the [crop preview](preview.jpg) for review. Each banner has its own full-size upload file. The SVG sources in `artwork` include the original site mark, the adapted profile and watermark, and both banner designs. The East Quay SVG embeds the illustration. The chart and lettering are vector paths. For exact device cropping, check the preview in Studio. See [YouTube branding guidance](https://support.google.com/youtube/answer/10456525?hl=en) and [profile translations](https://support.google.com/youtube/answer/2657964?hl=en).

## Video releases

| Order | Cut | Length | Files |
| --- | --- | --- | --- |
| 1 | Three Points | 4:40 | [Text, covers and subtitles](films/01-three-points/) |
| 2 | Ten High | 6:12 | [Text, covers and subtitles](films/02-ten-high/) |
| 3 | The Fourth Point | 6:32 | [Text, covers and subtitles](films/03-the-fourth-point/) |
| Short | Three Points | 1:57 | [Text, covers and subtitles](films/04-three-points-short/) |

The [playlist copy](channel/playlist.txt) covers the three films. Feature the first film for new viewers. Link the vertical Short to the full first film. Its story overlaps the first film, so keep it outside the trilogy playlist.

Each `films` folder groups the matching files by language code. Read the first line of the TXT as the title and the rest as the description. The widescreen descriptions include [chapter times](https://support.google.com/youtube/answer/9884579?hl=en). JPGs are 3840 × 2160 for films and 2160 × 3840 for the Short. For the Short, use the supplied cover if Studio offers [thumbnail uploads](https://support.google.com/youtube/answer/72431?hl=en). Otherwise choose the frame around 1:24. Caption files use [plain UTF-8 SRT](https://support.google.com/youtube/answer/2734698?hl=en).

- `en` English original, `es` Spanish, `fr` French, `it` Italian, `pt-br` Brazilian Portuguese, `ja` Japanese, `zh` Mandarin with Simplified Chinese text and `hi` Hindi.
- The full package adds `media` in the same folder order, with 32 MP4s and 28 audio-only M4A dubs. The smaller channel kit omits this folder. English and Spanish are 1080p stereo masters. The other six languages use the available 540p mono editions. All video files run at 24 fps. Each M4A contains the corresponding AAC soundtrack with no additional encoding.
- To keep one upload per cut, publish the English master with translated titles, descriptions and captions. Where [multi-language audio](https://support.google.com/youtube/answer/13338784?hl=en) is enabled, use the matching audio-only dub. The on-screen graphics and embedded captions stay in English. If localized graphics are more important, use the matching localized MP4. The fully localized MP4 includes its own audio.
- Review privately before release. Check embedded and optional subtitles for overlap, dub timing, translations and any automatically generated audio. Have a fluent reviewer check new copy. All films include synthetic voices. The English first film and Short also use AI-generated music and sound effects. Review [YouTube’s disclosure guidance](https://support.google.com/youtube/answer/14328491?hl=en) during upload.
- The four cuts follow the website release. Separate Blender edits, production tests and the web-only interactive paper summaries are outside the video set.

## Artwork and research credits

The four-bar logo follows Industrial Data’s navigation mark. The East Quay illustration used the built-in image generator and the [saved prompt](artwork/illustration-prompt.txt). The numerical layers were drawn from the data in the site’s `scripts/figure_data/home.json` and `noise-film.json`.

- The East Quay banner shows the final solvent concentration for [71 dryer batches](artwork/dryer-batches.csv). Points are in batch order. Orange marks the ten batches labelled high in the dataset. The line connects successive assays as a visual guide. The temperature banner shows minutes 13–141 of the runs, with one curve per batch on a common elapsed-minute scale. The points on batch 71 mark five-minute intervals. The dryer records come from [Predictor Explainer](https://github.com/industrial-data/predictor-explainer/blob/3a67b66a9a7b4bf869d0aa6edf544d0ed090cce6/data/dryer_dataset_imanol_et_al_2022.csv) © 2022 industrial-data, [BSD 3-Clause](artwork/predictor-explainer.txt). See [Arzac-Garmendia et al.](https://arxiv.org/abs/2209.09660) and [García-Muñoz et al.](https://doi.org/10.1021/ie0300023).
- The thumbnails pair frames from the original production with a trace from the corresponding study. The first film and Short use the first 30 constructed distillation yields in sample order. Ten High uses all 71 final solvent concentrations. The Fourth Point uses the first 12 objective values from the archived optimization example, separate from the fictional four-trial pilot. Each trace uses its own vertical scale.
- The distillation and optimization plots redraw selected values from [All you need is noise](https://github.com/industrial-data/all-you-need-is-noise/tree/0ec78fd4aa2c0cab0c202f1211190cb835c24a40) © 2026 Mattia Vallerio, Ehecatl Antonio del Rio Chanona and Francisco J. Navarro-Brull, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Paper](https://doi.org/10.1016/j.dche.2026.100290) · [Site credits](https://industrialdata.org/credits.html).
- The films and captions come from the Industrial Data [Three Points](https://industrialdata.org/films/three-points/), [Ten High](https://industrialdata.org/films/ten-high/) and [The Fourth Point](https://industrialdata.org/films/the-fourth-point/) productions. Existing English and Spanish SRTs are preserved. Other timed tracks were converted from WebVTT with the web-specific positioning removed.
