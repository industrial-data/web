# Three Points original media

This branch holds the lossless production audio, reusable 3D models and the two final MP4s for *Three Points*. Keep it separate from the website branch. The numbered parts are binary slices, ordered from 000.

[Open the production project on main](https://github.com/industrial-data/web/tree/main/films/three-points) for the editor, render scripts, captions, compact previews and checksums. From a checkout of main run

```sh
cd films/three-points
python3 restore.py all
```

With a copy of this branch already on disk, add `--from-dir /path/to/branch-root`. To recover a single file manually from this directory, concatenate only the parts inside its folder, for example

```sh
cat Three-Points-Short-Credits.mp4/*.part > /tmp/Three-Points-Short-Credits.mp4
```

The audio files prefixed with `short-` belong to the credited vertical edit. The other pair belongs to the widescreen film. The WAV takes in `takes.zip` cover both edits. The four glTF scenes in `scenes.zip` can be opened in Blender.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| Three-Points-3D.mp4 | 245426666 | `81f3e9af426be431e09730420088e5b70b2c37a9d9cb39f4215ede994724ffe4` |
| Three-Points-Short-Credits.mp4 | 98063020 | `544f8a1e89bb276a81e17e13fade0000337599c1341a1684f1e899a1ef084e21` |
| dialogue.flac | 16056216 | `3d835de8dc0ace59e689f99d7133d127676f3a0c011af6590dc6f02c8a43a100` |
| scenes.zip | 6254124 | `2f5ec9d48d01a22e40e73d15bfc08b880095a35af12cf56f9de6fd745ef049bd` |
| score-effects.flac | 22790215 | `313b82f8d12205a6dbe5a321062ebe6f69a9e0fd692d4aaf19e0b038dc3dcf54` |
| short-dialogue.flac | 7241134 | `f17ba82f6b82569d471bf60e2d81aa9411417a598fe61f61f5c76957135b8cf2` |
| short-score-effects.flac | 9937671 | `4b7d812562be2f952791e86b66ee053582bea06ba55574f2db3b2637c441cb9c` |
| takes.zip | 23834058 | `3c8e085021ba02ed148a11b14792164be1dffdb1b2e2834368ac4e7a48e90058` |
