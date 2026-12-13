#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../../work
python="${AUDIO_PYTHON:-python3}"
export FF="${FFMPEG:-ffmpeg}"
"$python" voices.py
"$FF" -v error -y -i ../../work/dialogue-en.wav -sample_fmt s16 ../dialogue-en.flac
"$python" ambience.py
"$python" score.py
