# Industrial Data

[Industrial Data on YouTube](https://www.youtube.com/@Industrial_Data) is for process engineers interested in data analytics and machine learning. Three animated films follow the engineers at the fictional East Quay plant as they investigate a drop in yield, compare dryer batches and choose their next experiment.

The website pairs three narrated two-minute summaries with interactive charts and the original research.

| Topic | Watch and explore | Read the research |
| --- | --- | --- |
| Industrial machine learning | [Two-minute overview](https://industrialdata.org/publications/review.html#summary) | [Industrial data science – a review](https://doi.org/10.1039/D1RE00541C) |
| Batch monitoring | [Two-minute case study](https://industrialdata.org/publications/batch.html#summary) | [Industrial Data Science for Batch Manufacturing Processes](https://arxiv.org/abs/2209.09660) |
| Synthetic noise | [Two-minute demonstration](https://industrialdata.org/publications/noise.html#summary) | [All you need is noise](https://doi.org/10.1016/j.dche.2026.100290) |

> [!IMPORTANT]
> **Safety first, always.**
>
> This material is for illustration, education and entertainment only. Never use it as operating instructions. Follow your site’s approved procedures and consult qualified personnel before making any changes.
>
> The authors and their affiliated organizations are not responsible for how viewers apply the material.

## Watch in your language

**English is the original language** of the site, research guides and East Quay films. The seven localizations share the same page structure. Choose a language below to open the live site or go straight to a film.

| Language | Site | Short · 1:57 | Film I · 4:40 | Film II · 6:12 | Film III · 6:32 |
| --- | --- | --- | --- | --- | --- |
| **English (original)** | [Home](https://industrialdata.org/) | [Short](https://industrialdata.org/#short) | [Three Points](https://industrialdata.org/films/three-points/) | [Ten High](https://industrialdata.org/films/ten-high/) | [The Fourth Point](https://industrialdata.org/films/the-fourth-point/) |
| Español | [Home](https://industrialdata.org/es/) | [Short](https://industrialdata.org/es/#short) | [Tres puntos menos](https://industrialdata.org/es/films/three-points/) | [Diez seguidos](https://industrialdata.org/es/films/ten-high/) | [El cuarto punto](https://industrialdata.org/es/films/the-fourth-point/) |
| Français | [Home](https://industrialdata.org/fr/) | [Short](https://industrialdata.org/fr/#short) | [Trois points](https://industrialdata.org/fr/films/three-points/) | [Dix lots de suite](https://industrialdata.org/fr/films/ten-high/) | [Le quatrième point](https://industrialdata.org/fr/films/the-fourth-point/) |
| Italiano | [Home](https://industrialdata.org/it/) | [Short](https://industrialdata.org/it/#short) | [Tre punti](https://industrialdata.org/it/films/three-points/) | [Dieci di fila](https://industrialdata.org/it/films/ten-high/) | [Il quarto punto](https://industrialdata.org/it/films/the-fourth-point/) |
| Português (Brasil) | [Home](https://industrialdata.org/pt-br/) | [Short](https://industrialdata.org/pt-br/#short) | [Três pontos](https://industrialdata.org/pt-br/films/three-points/) | [Dez seguidos](https://industrialdata.org/pt-br/films/ten-high/) | [O quarto ponto](https://industrialdata.org/pt-br/films/the-fourth-point/) |
| 日本語 | [Home](https://industrialdata.org/ja/) | [Short](https://industrialdata.org/ja/#short) | [３ポイント](https://industrialdata.org/ja/films/three-points/) | [１０バッチ連続](https://industrialdata.org/ja/films/ten-high/) | [４つ目の点](https://industrialdata.org/ja/films/the-fourth-point/) |
| 简体中文 | [Home](https://industrialdata.org/zh/) | [Short](https://industrialdata.org/zh/#short) | [三个百分点](https://industrialdata.org/zh/films/three-points/) | [连续十批超标](https://industrialdata.org/zh/films/ten-high/) | [第四个点](https://industrialdata.org/zh/films/the-fourth-point/) |
| हिन्दी | [Home](https://industrialdata.org/hi/) | [Short](https://industrialdata.org/hi/#short) | [तीन अंक](https://industrialdata.org/hi/films/three-points/) | [लगातार दस बैच](https://industrialdata.org/hi/films/ten-high/) | [चौथा बिंदु](https://industrialdata.org/hi/films/the-fourth-point/) |

The language menu keeps you on the same guide, lesson, film or credits page. With JavaScript enabled, it also keeps your place in the section. To hear a dub, switch the page language. To keep the original English soundtrack, choose a subtitle language in the video controls.

## East Quay films

Each production guide links to the MP4s, transcripts and captions for all eight languages, along with the original artwork, scripts and build instructions.

### Three Points

Elena and Tom have until Friday to recover three points of distillation yield. The [production guide](films/three-points/README.md) covers the widescreen film and the vertical Short. Both English cuts use ElevenLabs voices, music and sound effects. The [separate dialogue, music and effects tracks](films/three-points/README.md#english-soundtrack-and-dubbing) allow future dubs to replace just the dialogue. The [Spanish film and Short](films/three-points/README.md#tres-puntos-menos) use the Blender picture, Spanish dialogue and subtitles, and the same music and effects as the English cuts. The other six dubs retain their earlier soundtracks. Keep the separate `three-points-media` branch available to restore the original English masters, takes, audio stems and 3D models. The posters use frames at 83.8 seconds in the Short and 257.8 seconds in the film. The players load the videos on demand.

### Ten High

On Maya’s first shift, ten dryer batches in a row have too much residual solvent. The [production guide](films/ten-high/README.md) includes the data analysis, 3D dryer and screenplay. The English web and Blender editions share an ElevenLabs soundtrack with [separate dialogue, music and effects tracks](films/ten-high/README.md#english-soundtrack-and-dubbing).

### The Fourth Point

Maya’s team designs trials for a new coating on Tom’s last day at the plant. The [English Blender edition](films/the-fourth-point/README.md) follows the team as they use industrial AI to guide new trials and check plant documentation. The guide links to the model, editable project and five separate soundtrack tracks.

## Research site

The [Industrial Data homepage](https://industrialdata.org/) links three publication pages and three software repositories. All article text and links are present in the HTML. Each numbered section and subsection has a static lesson URL linked from its article. JavaScript adds topic selection, the year filter and teaching exercises. Run `python3 scripts/build_lessons.py` after editing lesson text in `scripts/sections/` to regenerate the lessons, article contents and sitemap. In each paper’s text file the fields are section number, PDF page, title, question, explanation and interpretation, separated by vertical bars.

The homepage and article navigation follow the review, the September 2022 chapter preprint, and the 2026 noise paper. The guides and matching lessons use responsive HTML tables and inline SVG figures built from the same published data as the films. Readers can compare models, select operating conditions and inspect plotted measurements by touch, mouse or keyboard. The article figures run without WebGL. Three.js is loaded only on publication hubs for the video player. Edit the written captions in `scripts/sections/visuals.txt`, then rebuild the pages. The `study` comments in the article HTML place comparisons beside their written explanations.

## Languages and translations

English pages live at the root, with no language prefix. Localized pages mirror those paths under `es/`, `fr/`, `it/`, `pt-br/`, `ja/`, `zh/` and `hi/`. Each page has a canonical URL, alternate links and a sitemap entry. The original film files are `watch/widescreen.mp4` and `watch/short.mp4`. Localized videos add the directory code before the extension, as in `widescreen-fr.mp4`.

Edit the English sources first. Update the matching English keys in the [Spanish catalogs](scripts/es/) and the [other six catalogs](scripts/i18n/). Run `python3 -B scripts/build_lessons.py` with Python 3.9 or later to regenerate the localized pages, menus, client dictionaries and asset hashes. Keep the original papers, source identifiers, measurements and model inputs intact. The six catalogs under `scripts/i18n/` use machine-assisted translation with manual edits, including rewritten dialogue. Have a fluent subject specialist review new translations before publication.

The keys in `scripts/i18n/runtime.json` cover interactive figures and exercises. For a new scenario, add the complete English observation with its computed values and translate it in each catalog. Unknown strings fall back to English. The visual tests check the results against the English data and observations.

### Dubbed videos and summaries

All seven localizations have dubbed films, a dubbed Short, open captions and transcripts. The English players use WebVTT tracks at the top of the picture so the original captions remain visible. The page build converts the Spanish SRTs for *Three Points* and its Short to WebVTT. The two sequels have separate Spanish tracks timed to the English performances.

- **Spanish** uses ElevenLabs voices on the Blender editions of [Three Points and the Short](films/three-points/README.md#tres-puntos-menos). [Ten High](films/ten-high/README.md#build-the-spanish-edition) and [The Fourth Point](films/the-fourth-point/README.md#el-cuarto-punto) use separately rendered graphics and Piper dialogue. The three Spanish paper summaries have translated captions with English narration.
- **French, Italian, Brazilian Portuguese, Japanese, Mandarin Chinese and Hindi** have translated on-screen text, posters, Kokoro dialogue, open captions and three localized two-minute narrations. They retain the camera moves, character performances, music and effects of the source films. Mandarin uses Simplified Chinese text. Each dub has a WebVTT file. Use the commands below for these six languages.

The [graphics catalog](scripts/i18n/film-graphics.json) maps English screen text to the six languages in its `languages` array. Use `#` for a batch, sample or equipment number. Keep instrument tags, names, citations and units intact. The compositor looks up each string at the point where it is drawn. A missing label stops the render. Edit text for the interactive publication summaries in the individual language catalogs and list the keys in `scripts/i18n/runtime.json`.

**Rebuild the picture with the existing audio.** The reference renderer uses Apple Silicon, Xcode Command Line Tools, Node.js 24 and Python 3.12 with PyAV, NumPy, SciPy, Pillow and `imageio-ffmpeg==0.8.2`. FFmpeg needs libass and libx264. Install the fonts listed in [fonts.cjs](films/three-points/source/es/fonts.cjs), Hiragino Sans, Hiragino Sans GB and Kohinoor Devanagari.

Build the [Three Points and Short camera clips](films/three-points/README.md#build-the-spanish-editions) with the two Spanish master builds. For the sequels, use the English [Ten High](films/ten-high/README.md#build-and-review-the-english-original) and [The Fourth Point](films/the-fourth-point/README.md) builds. The camera clips, motion files, textures and renderer sources live in the ignored work folders. The map pass uses the same depth test and camera paths to record which display pixels are visible. It runs once per camera build. Changing a translation only requires the picture pass.

From the repository root, with the film dependencies installed, run the following for all six languages. Pass film names to `film_maps.py` or use `--film short --language fr` with `render_editions.py` to limit the work. Use `--stills 4.5 11 62` to preview frames in the camera work folder under `preview/{language}/` or `--posters-only` for the covers.

```sh
export NODE_PATH="$PWD/films/three-points/work/spanish/node_modules:$PWD/films/three-points/work/node_modules"
python3 -B scripts/film_maps.py
python3 -B scripts/render_editions.py
python3 -B scripts/check_editions.py
python3 -B scripts/build_lessons.py
```

**Record new dialogue.** Install `kokoro-onnx==0.5.0`, `onnxruntime==1.22.1`, `misaki[ja,zh]==0.9.4` and a UniDic dictionary for Japanese. Put `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the [model release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) in a separate directory. The film builds supply the original effects and music at `films/{film}/work/score-effects.wav` and `films/three-points/work/vertical/final-score-effects.wav`.

Edit dialogue timing in `scripts/i18n/timeline.json`, closing captions in `scripts/i18n/cards.json` and translations in the catalogs. Use `--audition` to cache the voice takes and inspect timings. After preparing camera maps, run `python3 -B scripts/record_editions.py /path/to/models /path/to/cache --language fr --film short` to render a new dub with the same graphics pipeline. Run the media checks and page build again.

For browsers without WebGL, refresh the stills after changes to scene labels. With Playwright and Google Chrome available, run `node scripts/capture_stills.cjs` after building the pages. Pass language directories as arguments to render a subset. Run the page build again to update the hashes.

## GitHub Pages

Publish the repository root from the main branch in Settings → Pages. The site needs no build or dependencies. For a local preview, open index.html or run `python3 -m http.server` from the repository root. Update canonical URLs, publication metadata and sitemap.xml if the public address changes.

## Publications

The PDFs are unchanged copies distributed for noncommercial research dissemination. See [publication credits and licenses](papers/README.md) for individual terms. The repository LICENSE applies to the site code. The noise article chart uses the archived JMP model-importance workbook (CC BY 4.0). The Francisco, Antonio and Imanol portraits were supplied for this site. The other four portraits come from the author biographies on pages 1471–1472 of the review (CC BY 4.0 in the supplied edition). The publication cards show mean constructed yield in occupied flow–temperature bins, aligned dryer temperatures and a schematic audio subtraction analogy. In the actual noise study an independent feature provides a reference for model importance.

## Homepage data

The complete tower workbook in `all-you-need-is-noise` contains 253 dates and 23 process variables. The homepage, film, and heatmap use this version. Some review exercises intentionally use the incomplete `dist_tower_na.xlsx` workbook. The homepage reads the published bootstrap forest importances from the companion study, ranks just the 23 process variables and retains the original full-model percentages. The paired chart reports Pearson correlation on the same dates. A break in the line marks a gap over 30 days.

The dryer reads 71 batches. Each point on the solvent chart represents a single laboratory assay. The phase chart interpolates 31 positions per recorded phase, and the clock view retains individual reading times. Batch 1 is the reference unless the reader selects batch 1, in which case batch 12 is the reference.

Run `python3 -B scripts/prepare_home.py` with the research checkouts below to refresh the embedded data. Run `python3 -B scripts/build_lessons.py` after changes to the extracts, diagrams or interface. The browser code in `assets/process-history.js` needs no remote data or chart library.

## Process illustrations

Edit the homepage equipment diagrams in `scripts/diagrams/` and their data bindings in `scripts/process_art.py`. Run `python3 -B scripts/build_lessons.py` to update the static HTML. Animated paths indicate direction. Their speeds, equipment dimensions and instrument positions are illustrative. The column assumes steady state, one feed, two products, a total condenser and a partial reboiler. In the dryer, the level transmitter measures condensate in the receiver. The final solvent assay refers to the solids.

The batch film uses the phase changes recorded in `align.json`. It shows elapsed minutes first, then maps each of the three phases to 31 samples including its endpoints. Adjacent phase endpoints share an axis position. The next scene retains the actual durations so that differences in heating time remain visible.

## Rebuilding the interactive charts

The published site runs offline as plain HTML, CSS and JavaScript. Each section maps to a source-backed chart and an interpretation prompt in `scripts/sections/experiments.txt`. The chart data are stored in `scripts/figure_data` and embedded in the lesson HTML by `scripts/build_lessons.py`.

To recompute the extracts, place checkouts of `industrial-data/predictor-explainer` and `industrial-data/all-you-need-is-noise` beside this repository, or set `RESEARCH_CHECKOUTS` to their parent directory. Use the revisions listed in `scripts/research_sources.py` (the Predictor Explainer data revision is on its v3 branch). Run `python3 -B scripts/prepare_figures.py` with NumPy and openpyxl, then refresh the homepage and review network extracts and rebuild the pages. The extraction checks each input file against the pinned Git object. The two-state and inventory calculations implement the documented equations or parameter subsets linked in their captions. See [Sources and reuse](credits.html) for the applicable notices.

## Two-minute paper summaries

Each article opens with twelve ten-second scenes. Edit the captions, data selections and lesson links in `scripts/paper_films.py`, then run `python3 scripts/build_lessons.py`. The generated HTML contains the transcript and chart data. The player in `assets/paper-film.js` keeps captions and controls inside the fullscreen player. The equipment in `assets/industrial-equipment.js` and the animated plots in `assets/paper-scene.js`, `assets/review-film.js` and `assets/noise-film.js` render with the bundled [Three.js library](licenses/three.txt).

The review film’s tree, dated trend, and hexagon maps render in `assets/review-film.js`. The overfitting scene uses the noise-input yield spans from the linked neural-network results. To regenerate the preceding flow-only teaching curves, run `python3 scripts/prepare_review_network.py` with NumPy, then rebuild the pages.

The noise film uses the archived oil-mixture PCA, I-optimal response-surface design and probability-of-improvement search. Run `python3 scripts/prepare_noise_film.py` with NumPy and openpyxl to refresh its extracts from the pinned research checkout. For the fitted tree and digitized neural response profiles, run `python3 scripts/prepare_noise_supervised.py` with LightGBM, NumPy, OpenPyXL, Pillow and PyMuPDF. Then rebuild the pages.

Browsers without WebGL play the captions alongside a still for each scene. With reduced motion enabled, the player holds each scene at the same eight-second position while the recording and captions continue. After changing a visual, refresh its WebP in `assets/film-stills/` by capturing the animation canvas eight seconds into that scene.


The three original English MP3 recordings in `assets/narration/` use Kokoro v1.0’s American English Heart voice. Each file runs for two minutes, with spoken captions timed to each scene. The recording drives the animation clock during playback.

To re-record after editing captions, install `kokoro-onnx==0.5.0` and `imageio-ffmpeg` in a local Python 3.12 environment. Download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the [model release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) into a directory outside the site. Run `python scripts/record_narration.py /path/to/that/directory`, optionally adding `--paper batch`, `--paper noise` or `--paper review`. Rebuild the pages with `python scripts/build_lessons.py` to update the visible captions and transcripts.

## Checking visual changes

After changing CSS, JavaScript or film stills, run `python3 -B scripts/build_lessons.py` to refresh the content hashes in the asset URLs. Each film shares one version across all twelve stills. This prevents a returning browser from pairing a new diagram with a cached stylesheet or player.

Run the following from the repository root with Node.js 24 and Git. The temporary installation is only for tests. Use the base branch or a known commit as the last argument to check that the original English research recordings, transcripts and captions are unchanged.

```sh
test_dir=$(mktemp -d)
npm install --prefix "$test_dir" jsdom@31.2.0
NODE_PATH="$test_dir/node_modules" node scripts/check_visuals.cjs main
```

The check exercises all eight languages, charts, scenario controls, chapter seeking and fallback images at two simulated widths. It also checks the strings that the Three.js summaries draw on their textures. It checks language links, subtitle tracks, local links and fragments. It also compares the language tables in this README and the three production guides with the film pages, videos, transcripts and captions. Inspect video playback, the rendered WebGL scenes and responsive layout separately in a browser.
