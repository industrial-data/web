#!/usr/bin/env bash
# Build in work/ to keep the archived inputs and tracked sources unchanged.
set -euo pipefail
cd "$(dirname "$0")"

export FPS=24 OPENBLAS_NUM_THREADS=1
action=${1:-all}
case "$action" in
  all|wide|short|check|audio|voices|scenes|edit) ;;
  *) echo "Use all, wide, short, check, audio, voices, scenes or edit." >&2; exit 2 ;;
esac
mkdir -p work
cp -Rp source/. work/
cd work
mkdir -p art clips out scenes review vertical/{parts,clips,still,out}
if [[ "$action" = voices || "${REVOICE:-0}" = 1 || "${LEGACY_AUDIO:-0}" = 1 ]]; then
  if [[ ! -f .takes-ready ]]; then
    python3 ../restore.py takes
    python3 - <<'PY'
from pathlib import Path
from zipfile import ZipFile
with ZipFile('../originals/takes.zip') as archive:
    for name in archive.namelist():
        path = Path(name)
        assert path.parent in (Path("takes"), Path("vertical/takes")) and path.suffix==".wav"
        if not path.exists():
            archive.extract(name)
PY
    touch .takes-ready
  fi
  if [[ "$action" = voices || "${REVOICE:-0}" = 1 ]]; then
    models=${KOKORO_DIR:?Set KOKORO_DIR to the directory containing the two Kokoro model files}
    for model in kokoro-v1.0.onnx voices-v1.0.bin; do
      test -s "$models/$model"
      ln -sf "$(realpath "$models/$model")" "$model"
    done
    python3 voice.py
    (cd vertical && python3 talk.py)
  fi
  python3 mix.py
  (cd vertical && python3 score.py && python3 coda.py && python3 cc.py)
elif [[ "$action" != scenes ]]; then
  python3 ../soundtrack.py
  cp ../captions/{Recording-script.txt,Three-Points-3D.en.srt} out/
  cp ../captions/Three-Points-Short-Credits.en.srt vertical/out/
fi
if [[ "$action" = audio || "$action" = voices ]]; then
  echo 'Finished the mixes in work/mix.wav and work/vertical/final-mix.wav.'
  exit 0
fi
if [[ ! -f node_modules/three/package.json || package-lock.json -nt node_modules/.package-lock.json ]]; then
  npm ci --no-audit --no-fund
fi
if [[ "$action" != edit ]]; then
  node set.cjs yard
  node set.cjs deck
  node set.cjs room end
  node set.cjs room waiting
  cp dials.png pending.png
  node set.cjs room
  python3 glb.py
  if [[ "$action" = scenes ]]; then exit 0; fi
  for f in {room,result,deck,home,yard}.{vert,json,idx} dials.png pending.png; do
    ln -sf "../$f" "vertical/$f"
  done
  (cd vertical && node display.cjs)
fi
if [[ "$action" = check ]]; then
  W=1536 python3 shoot.py 0 look
  node edit.cjs frames 18
  (cd vertical && W=900 python3 shoot.py 0 press && node edit.cjs frames 60)
  python3 ../verify.py
  exit 0
fi
if [[ "$action" != short ]]; then
  if [[ "$action" != edit ]]; then
    export W=1536
    python3 shoot.py 0 quay look drum road sun crown rails shift wake blue inlet closing radio back press port focus head home monday shiftend
    python3 shoot.py 0 meeting duo tom elena lab card hist bridge team console evidence key over
    cp pending.png dials.png
    python3 shoot.py 0 wait
    node set.cjs room
    python3 shoot.py 0 status yes
  fi
  node edit.cjs 0 19
  node edit.cjs 19 34
  node edit.cjs 34 46
  node edit.cjs 46 59
  bash master.sh
fi
if [[ "$action" != wide ]]; then
  cd vertical
  if [[ "$action" != edit ]]; then
    export W=900
    python3 shoot.py 0 look quay rails route drum crown blue sun closing radio port press tom elena lab card hist bridge team over duo no wait status yes home monday shiftend
  fi
  node edit.cjs 0 16
  node edit.cjs 16 25
  node edit.cjs 25 34
  node edit.cjs 34 35
  bash finish.sh
fi
