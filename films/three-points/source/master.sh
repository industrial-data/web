#!/usr/bin/env bash
set -euo pipefail
mkdir -p out
cat > art/cuts.txt <<'END'
file 'p0.mp4'
file 'p19.mp4'
file 'p34.mp4'
file 'p46.mp4'
END
cat > art/chapters.txt <<'END'
;FFMETADATA1
title=Three Points
comment=A fictional industrial AI film inspired by a distillation teaching case.
[CHAPTER]
TIMEBASE=1/1000
START=0
END=79999
title=The cost of standing still
[CHAPTER]
TIMEBASE=1/1000
START=80000
END=151349
title=The sensor that measures nothing
[CHAPTER]
TIMEBASE=1/1000
START=151350
END=280000
title=Before the sample
END
ffmpeg -v error -y -f concat -safe 0 -i art/cuts.txt -i mix.wav -i art/chapters.txt -map_metadata 2 -map_chapters 2 -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -ar 48000 -af volume=0.6dB -metadata:s:a:0 language=eng -movflags +faststart out/Three-Points-3D.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,duration,nb_frames -of compact out/Three-Points-3D.mp4
