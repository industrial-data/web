#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=en_US.UTF-8
export NODE_PATH="$PWD/../three-points/work/node_modules${NODE_PATH:+:$NODE_PATH}"
runtime="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node"
if [[ -z "${NODE:-}" && -x "$runtime" ]]; then export NODE="$runtime"; fi
python="${PYTHON:-../three-points/work/env/bin/python}"
blender=("${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b --factory-startup --python-exit-code 1)
action="${1:-help}"
shift || true
mkdir -p work
case "$action" in
 prepare) "$python" prepare.py ;;
 project) "${blender[@]}" --python film.py ;;
 unit|proof|edges|render)
    export UNIT="$1" MODE="$action"
    shift
    if [[ "$action" == unit ]]; then
        "${blender[@]}" --python film.py
    else
        "${blender[@]}" "work/$UNIT.blend" --python render.py -- "$@"
    fi ;;
 full) MODE=full "${blender[@]}" 'The Fourth Point.blend' --python render.py -- "$@" ;;
 check) "${blender[@]}" 'The Fourth Point.blend' --python check.py ;;
 audio) "$python" soundtrack.py "$@" ;;
 edit) "$python" finish.py "$@" ;;
 verify) "$python" verify.py ;;
 pair) "$python" pair.py ;;
 review) "$python" review.py ;;
 *) echo "prepare project unit/proof/edges/render UNIT [shots] full check audio edit verify pair review";;
esac
