# Industrial Data

Static research site for https://industrialdata.org/. The homepage links three publication pages and three software repositories. All article text and links are present in the HTML. Each numbered section and subsection has a static lesson URL linked from its article. JavaScript adds topic selection, the year filter and teaching exercises. Run `python3 scripts/build_lessons.py` after editing lesson text in `scripts/sections/` to regenerate the lessons, article contents and sitemap. In each paper’s text file the fields are section number, PDF page, title, question, explanation and interpretation, separated by vertical bars.

The homepage and article navigation follow the review, the September 2022 chapter preprint, and the 2026 noise paper. The guides and matching lessons use responsive HTML tables and inline SVG figures built from the same published data as the films. Readers can compare models, select operating conditions and inspect plotted measurements by touch, mouse or keyboard. The article figures run without WebGL. Three.js is loaded only on publication hubs for the video player. Edit the written captions in `scripts/sections/visuals.txt`, then rebuild the pages. The `study` comments in the article HTML place comparisons beside their written explanations.

## Languages and translations

Choose [English](index.html), [Español](es/index.html), [Français](fr/index.html), [Italiano](it/index.html), [Português do Brasil](pt-br/index.html), [日本語](ja/index.html), [简体中文](zh/index.html) or [हिन्दी](hi/index.html). The language menu links to the same guide, lesson, film or credits page. With JavaScript enabled it preserves the section anchor. Each edition has a canonical URL, alternate links and sitemap entries.

Edit the English sources and the matching English keys in `scripts/es/*.json` and `scripts/i18n/{language}.json`. Run `python3 -B scripts/build_lessons.py` with Python 3.9 or later. This generates the localized pages, menu, client dictionaries and asset hashes. Keep the original papers, source identifiers, measurements and model inputs intact. The six new catalogs use machine-assisted translation with manual edits, including rewritten dialogue. Have a fluent subject specialist review them before publication.

The keys in `scripts/i18n/runtime.json` cover interactive figures and exercises. For a new scenario, add the complete English observation with its computed values and translate it in each catalog. Unknown strings fall back to English. The visual tests check the results against the English data and observations.

### Dubbed videos and summaries

The six new editions each include three narrated two-minute summaries, three widescreen films and a vertical short. Mandarin uses Simplified Chinese text. The dubs retain the original music, effects and images, including English graphics. Each MP4 has open captions, a matching WebVTT file and a text transcript. The Spanish research summaries retain the English narration.

For the dubs, install `kokoro-onnx==0.5.0`, `onnxruntime==1.22.1`, `imageio-ffmpeg==0.8.2`, `numpy`, `scipy` and `misaki[ja,zh]==0.9.4` in a Python 3.12 environment. Install a UniDic dictionary for Japanese. Put `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the [model release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) in a separate directory. The film builds supply the original effects and music at `films/{film}/work/score-effects.wav` and `films/three-points/work/vertical/final-score-effects.wav`. Rendering needs FFmpeg with libass and fonts covering the target script. The supplied font choices are for macOS.

Edit dialogue timing in `scripts/i18n/timeline.json`, closing captions in `scripts/i18n/cards.json` and translations in the catalogs. Omit the language and film flags to render all six editions. Use `--audition` to cache the voice takes and inspect timings before encoding. The media checks use PyAV and NumPy.

```sh
python3 -B scripts/record_editions.py /path/to/models /path/to/cache --language fr --film short
python3 -B scripts/check_editions.py
python3 -B scripts/build_lessons.py
```

For browsers without WebGL, refresh the stills after changes to scene labels. With Playwright and Google Chrome available, run `node scripts/capture_stills.cjs` after building the pages. Pass language directories as arguments to render a subset. Run the page build again to update the hashes.

## Three Points

The homepage plays the 1:57 vertical edit. The [full film](films/three-points/index.html) and [película completa](es/films/three-points/index.html) pages play the 4:40 widescreen edit and link to the corresponding transcript. Both editions have captions in the picture. The WebP posters in `films/three-points/watch/` come from frames at 83.8 seconds in the short and 257.8 seconds in the film. The players request the video on demand.

| Language | Film · 4:40 | Vertical Short · 1:57 |
| --- | --- | --- |
| English | [Three Points](films/three-points/watch/widescreen.mp4) | [Watch the Short](films/three-points/watch/short.mp4) |
| Español de España | [Tres puntos menos](films/three-points/watch/widescreen-es.mp4) | [Ver el corto](films/three-points/watch/short-es.mp4) |

The [film project](films/three-points/README.md) includes the editable scenes, scripts, captions and rebuild instructions. Keep the separate `three-points-media` branch available for restoring the original English masters, takes, audio stems and 3D models.

## Ten High

The [second East Quay film](films/ten-high/index.html) follows the crew from *Three Points* through a dryer investigation. Both full-length film pages link to the 6:12 sequel in the same language. Watch [Ten High in English](films/ten-high/index.html) or [Diez seguidos in Spanish](es/films/ten-high/index.html). The English and Spanish cuts each include their own dialogue, graphics, captions and transcript. The [film project](films/ten-high/README.md) includes the data analysis, 3D dryer, script and rebuild instructions.

## The Fourth Point

[The Fourth Point](films/the-fourth-point/index.html) and [El cuarto punto](es/films/the-fourth-point/index.html) close the East Quay trilogy. The 6:32 finale follows Maya’s team as they design trials for a new coating. Both versions have spoken dialogue, open captions, graphics, downloadable video and a transcript in the selected language. The [film project](films/the-fourth-point/README.md) explains the research, the new pilot simulation and the rendering workflow.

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

The check exercises all eight languages, charts, scenario controls, chapter seeking and fallback images at two simulated widths. It also checks language links, film paths, local links and fragments. Inspect video playback, the rendered WebGL scenes and responsive layout separately in a browser.
