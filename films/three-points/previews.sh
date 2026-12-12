#!/usr/bin/env bash
# Use the current picture edits and lossless stereo mixes, including the new closing take.
set -euo pipefail
cd "$(dirname "$0")"
dest=work/previews
mkdir -p "$dest"
proxy(){
  local name=$1 movie=$2 mix=$3 lang=$4
  local bitrate=535k gain=0.6dB
  if [[ "$name" = short* ]]; then bitrate=1050k; gain=0.55dB; fi
  if [[ ! -s "$movie" || ! -s "$mix" ]]; then
    echo "Build $movie and $mix first. See the film README." >&2
    exit 1
  fi
  for pass in 1 2; do
    extra=(-an -f null /dev/null)
    if [[ "$pass" = 2 ]]; then
      extra=(-c:a aac -ac 2 -b:a 144k -af "volume=$gain" -metadata:s:a:0 "language=$lang"
             -metadata:s:v:0 "language=$lang" -movflags +faststart "$dest/$name.mp4")
    fi
    ffmpeg -y -hide_banner -loglevel error -threads 3 -i "$movie" -i "$mix" \
      -map 0:v:0 -map 1:a:0 -map_chapters 0 -vf "hqdn3d=2:1.75:3:3" -filter_threads 1 \
      -pix_fmt yuv420p -c:v libx264 -preset slow -threads 6 -tune animation -b:v "$bitrate" \
      -pass "$pass" -passlogfile "$dest/$name" -g 120 "${extra[@]}"
  done
  ls -lh "$dest/$name.mp4"
}
case "${1:-en}" in
  en)
    proxy short work/vertical/out/Three-Points-Short-Credits.mp4 work/vertical/final-mix.wav eng
    proxy widescreen work/out/Three-Points-3D.mp4 work/mix.wav eng ;;
  es) proxy widescreen-es work/spanish/out/Tres-puntos-menos.mp4 work/spanish/mix.wav spa ;;
  short-es) proxy short-es work/spanish/short/out/Tres-puntos-menos-Short.mp4 work/spanish/short/mix.wav spa ;;
  *) echo "Use en, es or short-es." >&2; exit 2 ;;
esac
