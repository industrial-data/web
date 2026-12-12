#!/bin/bash
set -euo pipefail
out=out/Three-Points-Short-Credits.mp4
printf "file p0.mp4\nfile p16.mp4\nfile p25.mp4\nfile p34.mp4\n" > parts/cuts
ffmpeg -v error -y -f concat -safe 0 -i parts/cuts -i final-mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -ar 48000 -af volume=0.55dB -metadata:s:a:0 language=eng -metadata title="Three Points | Can AI save the plant?" -metadata comment="A dramatization based on a distillation teaching case. Fictional plant and trial. Mowbray et al. (2022), https://doi.org/10.1039/D1RE00541C and Vallerio et al. (2026), https://doi.org/10.1016/j.dche.2026.100290" -movflags +faststart "$out"
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,duration,nb_frames -of compact "$out"
