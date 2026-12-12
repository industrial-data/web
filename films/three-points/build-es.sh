#!/usr/bin/env bash
# Build the Spanish editions separately from the English project.
set -euo pipefail
format=wide
stem=score-effects
if [[ "${1:-}" = short ]]; then
  format=short
  stem=short-score-effects
  shift
fi
action=${1:-all}
case "$action" in
  all|audio|voices|check|edit) ;;
  dub) picture=$(realpath "${2:?Supply the Spanish picture MP4}") ;;
  *) echo "Use [short] followed by all, audio, voices, check, edit or dub <picture.mp4>." >&2; exit 2 ;;
esac
cd "$(dirname "$0")"
python3 restore.py "$stem"
root="$PWD/work/spanish"
target="$root"
if [[ "$format" = short ]]; then target="$root/short"; fi
mkdir -p "$target"/{out,clips,review}
cp -p source/es/{dialogue.py,mix.py,voice.py} "$target/"
if [[ "$format" = short ]]; then
  cp -p source/es/short/* source/vertical/cuts.json "$target/"
  cp -p source/vertical/dialog.json "$target/lock.json"
else
  cp -p source/lock.json source/es/{voices.flac,cues.json,chapters.txt} "$target/"
fi
(
  cd "$target"
  if [[ "$action" = voices || "${REVOICE:-0}" = 1 ]]; then
    python3 voice.py
  fi
  python3 mix.py
)
if [[ "$action" = audio || "$action" = voices ]]; then exit 0; fi

if [[ "$action" = dub ]]; then
  video=(-i "$picture")
else
  cp -p source/{set.cjs,male.json,female.json,package*.json} source/es/{fonts,screens}.cjs "$root/"
  cp -Rp source/graph "$root/"
  cp -p source/es/{clips.py,render.cpp} "$target/"
  flags=(-O3 -ffast-math -mcpu=native -std=c++17 -fblocks)
  mode=(all)
  if [[ "$format" = short ]]; then
    cp -p source/vertical/{shots.py,display.cjs,edit.cjs} "$target/"
    mkdir -p "$target"/{parts,still}
    flags+=(-DPORTRAIT)
    mode=(--short all)
    export FILM_LANG=es
  else
    cp -p source/{shots.py,timeline.json} source/es/edit.cjs "$target/"
    mkdir -p "$target/art"
  fi
  cd "$root"
  if [[ ! -f node_modules/three/package.json || package-lock.json -nt node_modules/.package-lock.json ]]; then
    npm ci --no-audit --no-fund --ignore-scripts
  fi
  if [[ "$action" != edit ]]; then
    node set.cjs yard
    node set.cjs deck
    node set.cjs room --es waiting
    cp dials.png pending.png
    node set.cjs room --es
    node set.cjs room --es end
    cd "$target"
    if [[ "$format" = short ]]; then
      for f in ../{room,result,deck,home,yard}.{vert,json,idx} ../{dials,pending}.png; do
        ln -sf "$f" .
      done
      node display.cjs --es
    fi
    clang++ "${flags[@]}" render.cpp -o render
    if [[ "$action" = check ]]; then
      if [[ "$format" = short ]]; then
        python3 clips.py --short all press
        node edit.cjs frames 60
      else
        python3 clips.py test lab card radio quay elena closing wait
        python3 clips.py all look
        node edit.cjs frames 18
      fi
      exit 0
    fi
    python3 clips.py "${mode[@]}"
  fi
  cd "$target"
  if [[ "$format" = short ]]; then
    parts=parts
    cuts=(0 16 25 34 35)
  else
    parts=art
    cuts=(0 19 34 46 59)
  fi
  : >"$parts/cuts.txt"
  for ((i=0; i<${#cuts[@]}-1; i++)); do
    node edit.cjs "${cuts[i]}" "${cuts[i+1]}"
    printf "file 'p%s.mp4'\n" "${cuts[i]}" >>"$parts/cuts.txt"
  done
  video=(-f concat -safe 0 -i "$parts/cuts.txt")
fi
cd "$target"
if [[ "$format" = short ]]; then
  meta=(-map_chapters -1 -metadata title="Tres puntos menos"
        -metadata comment="La planta y la prueba son ficticias. Basada en un caso didáctico de destilación. Mowbray et al. (2022), https://doi.org/10.1039/D1RE00541C y Vallerio et al. (2026), https://doi.org/10.1016/j.dche.2026.100290")
  output=out/Tres-puntos-menos-Short.mp4
  gain=0.55dB
else
  meta=(-i chapters.txt -map_metadata 2 -map_chapters 2)
  output=out/Tres-puntos-menos.mp4
  gain=0.6dB
fi
ffmpeg -v error -y "${video[@]}" -i mix.wav "${meta[@]}" \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -ar 48000 -af "volume=$gain" \
  -metadata:s:a:0 language=spa -metadata:s:v:0 language=spa -movflags +faststart "$output"
