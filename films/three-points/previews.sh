#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 restore.py
mkdir -p work/previews
dest=work/previews
proxy(){
 out="$dest/$1"
 for pass in 1 2;do
 extra=(-an -f null /dev/null)
 if [ "$pass" == 2 ];then extra=(-c:a aac -ac 1 -b:a 56k -movflags +faststart "$out.mp4");fi
 ffmpeg -y -hide_banner -loglevel error -threads 3 -i "$2" -map 0:v:0 -map 0:a:0 -map_chapters -1 -vf "scale=$3:flags=lanczos,hqdn3d=2:1.75:3:3" -filter_threads 1 -pix_fmt yuv420p -c:v libx264 -preset slow -threads 6 -tune animation -b:v "$4" -pass "$pass" -passlogfile "$dest/$1" -g 120 "${extra[@]}"
 done
 ls -lh "$out.mp4"
}
proxy short originals/Three-Points-Short-Credits.mp4 540:960 433k
proxy widescreen originals/Three-Points-3D.mp4 960:540 150k
