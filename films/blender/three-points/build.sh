#!/usr/bin/env bash
# Run from this directory. Stage the compositor and locked reference tracks locally.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=en_US.UTF-8
export ORIGINAL="$PWD/work/original"
export NODE_PATH="$PWD/work/node_modules${NODE_PATH:+:$NODE_PATH}"
runtime="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
if [[ -z "${NODE:-}" && "$(command -v node)" == */ChatGPT.app/* && -x "$runtime" ]]; then
    export NODE="$runtime"
else
    export NODE="${NODE:-node}"
fi
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
python=work/env/bin/python
baseline=d6b26d9075c80d5b58d8cd5ec86dac7a9241427b4edc7b261a17cbd751502465
bridge=7bb410676253997ff174edc08a460f7e49baeeea
batch=("$BLENDER" -b --factory-startup --python-exit-code 1)
action="${1:-help}"
if [[ $# -gt 0 ]]; then shift; fi
case "$action" in
  setup)
    mkdir -p "$ORIGINAL/watch"
    cp -R ../../three-points/source "$ORIGINAL/"
    for cut in widescreen short; do
      git -C ../../.. show "$baseline:films/three-points/watch/$cut.mp4" > "$ORIGINAL/watch/$cut.mp4"
    done
    if [[ ! -x "$python" ]]; then "${PYTHON:-python3}" -m venv work/env; fi
    "$python" -m pip install -r requirements.txt
    if [[ ! -d work/node_modules/@napi-rs ]]; then
      cp "$ORIGINAL"/source/package*.json work/
      npm ci --prefix work
    fi
    ;;
  mcp-setup)
    if [[ ! -e work/mcp ]]; then
      git clone --no-checkout https://github.com/ahujasid/mcp-for-blender.git work/mcp
      git -C work/mcp checkout --detach "$bridge"
    fi
    [[ "$(git -C work/mcp rev-parse HEAD)" == "$bridge" ]]
    "$python" -m pip install ./work/mcp
    ;;
  connect) "$BLENDER" --factory-startup --python connect.py ;;
  check|build|stop) "$python" session.py "$action" ;;
  project) "${batch[@]}" --python film.py ;;
  check-takes) "$python" check_takes.py "$@" ;;
  check-scene) "${batch[@]}" 'Three Points.blend' --python check_scene.py ;;
  render)
    UNIT=yard WIDTH=1152 SAMPLES=8 "${batch[@]}" --python film.py --python render.py -- \
      0 7 11 19 4 43 48 51 13 20 21 25 28 29 34 39 42 46 47
    UNIT=deck WIDTH=1152 SAMPLES=8 "${batch[@]}" --python film.py --python render.py -- 54 55 56 57 58
    UNIT=gauge WIDTH=1280 SAMPLES=12 "${batch[@]}" --python film.py --python render.py -- 35 36 37 38
    UNIT=room WIDTH=1024 SAMPLES=8 "${batch[@]}" --python film.py --python render.py -- \
      1 17 8 23 3 10 18 26 27 31 45 53 2 5 9 12 14 30 44 49 50 52 6 15 16 22 24 32 33 40 41
    ;;
  plates)
    for unit in room yard deck; do
      UNIT="$unit" STILL=1 OUT=plates WIDTH=2112 SAMPLES=16 "${batch[@]}" "work/$unit.blend" --python render.py --
    done
    ;;
  portrait)
    for unit in room gauge yard deck; do
      UNIT="$unit" "${batch[@]}" "work/$unit.blend" --python portrait.py --
    done
    ;;
  full)
    OUT=full WIDTH=1920 STEP=1 SAMPLES="${SAMPLES:-32}" "${batch[@]}" 'Three Points.blend' --python render.py -- "$@"
    ;;
  edit) "$python" finish.py "$@" ;;
  short) "$python" short.py "$@" ;;
  verify-short) "$python" verify_short.py ;;
  release) "$python" release.py ;;
  verify) "$python" verify.py ;;
  *) echo "Use setup, mcp-setup, connect, check, build, stop, project, check-scene, check-takes, render, plates, portrait, full, edit, short, release, verify, or verify-short." ;;
esac
