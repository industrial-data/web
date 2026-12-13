# Three Points

East Quay I · 4:40 film · 1:57 Short · 24 fps

Elena and Tom have until Friday to recover three points of distillation yield. On Monday, Tom’s daughter is supposed to start her apprenticeship at the plant.

The [five original storyboards](art/), [image prompts](art/prompts.md#original-image-prompts) and [ChatGPT film brief](art/prompts.md#original-chatgpt-film-brief) document the first cinematic cut. The 3D film and Short build independently of the artwork.

[Blender project and rebuild instructions](../blender/three-points/README.md) · [Concept art](art/) · [Transcript](captions/Recording-script.txt) · [YouTube package](../../youtube/README.md)

## English soundtrack and dubbing

[Film](soundtrack/widescreen/) and [Short](soundtrack/short/) have independent 48 kHz stereo dialogue, music, ambience, scene effects and suspense tracks from ElevenLabs. Run `python3 soundtrack.py` with FFmpeg on PATH to sum the stems. The Blender projects link to these files. Keep them in place.

## Tres puntos menos

The [Spanish film and Short](../blender/three-points/es/README.md) have separate voice takes, transcripts, timed captions and a clean picture for the Blender timeline.

## Research and credits

The plant, people and trial are fictional. The workbook pairs 253 snapshots from the [Distillation tower dataset on OpenMV.net](https://openmv.net/info/distillation-tower) (contact Kevin Dunn) with a constructed yield. See [engineering notes](research/Research-notes.txt) for assumptions, data attribution and model limitations. To repeat the numerical checks, run

```sh
python3 -m pip install -r research/requirements.txt
python3 research/check_case.py research/distillation_tower_noise_paper.xlsx
```

The film draws on [Mowbray et al. (2022)](https://doi.org/10.1039/D1RE00541C) and [Vallerio, del Rio Chanona and Navarro-Brull (2026)](https://doi.org/10.1016/j.dche.2026.100290). Character meshes derive from the [MakeHuman](https://github.com/makehumancommunity/makehuman) CC0 base and targets. Blender renders the characters and sets. See the [site credits](../../credits.html) for research material attribution.
