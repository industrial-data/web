#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work/{clips,out,review} captions watch
export NODE_PATH="$PWD/work/node_modules:$PWD/../three-points/work/node_modules${NODE_PATH:+:$NODE_PATH}"
if [[ "${1:-all}" =~ ^(cameras|stills|edit|all|spanish|poster)$ ]] && ! node -e "require('three');require('@napi-rs/canvas')" 2>/dev/null; then
  cp ../three-points/source/package{,-lock}.json work/
  (cd work && npm ci)
fi
case "${1:-all}" in
  spanish) shift; python3 -B source/es/produce.py "$@" ;;
  analysis) shift; python3 -B source/analysis.py "$@" ;;
  audio)
    python3 -B source/voice.py
    python3 -B source/mix.py ;;
  cameras)
    shift
    python3 -B source/prepare.py
    python3 -B source/cameras.py replace "$@"
    python3 -B source/poster.py ;;
  poster) python3 -B source/poster.py ;;
  stills) shift; python3 -B source/encode.py stills "$@" ;;
  edit) python3 -B source/encode.py full ;;
  verify) python3 -B source/verify.py ;;
  all)
    for step in analysis audio cameras stills edit verify; do bash build.sh "$step"; done ;;
  *) echo 'Choose spanish, analysis, audio, cameras, poster, stills, edit, verify or all.' >&2; exit 2 ;;
esac
