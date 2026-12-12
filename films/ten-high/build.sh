#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work/{out,clips,review}
export NODE_PATH="$PWD/work/node_modules:$PWD/../three-points/work/node_modules${NODE_PATH:+:$NODE_PATH}"
if ! node -e "require('three');require('@napi-rs/canvas')" 2>/dev/null; then
  cp ../three-points/source/package{,-lock}.json work/
  (cd work && npm ci)
fi
case "${1:-all}" in
  spanish) shift; python3 -B source/es/produce.py "$@" ;;
  analysis) python3 -B source/analysis.py ;;
  audio)
    python3 source/voice.py
    python3 source/mix.py
    python3 source/subtitles.py ;;
  cameras)
    python3 source/prepare.py
    python3 -B source/cameras.py full ;;
  stills) shift; python3 source/encode.py stills "$@" ;;
  closeup) python3 source/closeup.py ;;
  edit) python3 source/encode.py full ;;
  verify) python3 source/verify.py ;;
  all)
    for step in audio cameras stills closeup edit verify; do bash build.sh "$step"; done ;;
  *) echo 'Choose spanish, analysis, audio, cameras, stills, closeup, edit, verify or all.' >&2; exit 2 ;;
esac
