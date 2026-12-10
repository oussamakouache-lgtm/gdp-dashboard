#!/usr/bin/env bash
# Usage: analyze_ref.sh <reference.mp4> <workdir>
# Makes 1-fps timestamped contact sheets (6x4 = 24 s each) + speech pauses list.
set -euo pipefail
IN="$1"; W="$2"; mkdir -p "$W/f1"
cp "$IN" "$W/ref.mp4"
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height -of compact "$W/ref.mp4"
ffmpeg -loglevel error -y -i "$W/ref.mp4" -vf "fps=1,scale=300:-1,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='%{eif\:t+0.5\:d}s':x=6:y=6:fontsize=26:fontcolor=yellow:box=1:boxcolor=black@0.7" "$W/f1/f_%03d.jpg"
N=$(ls "$W/f1" | wc -l); i=0
while [ $((i*24)) -lt "$N" ]; do
  ffmpeg -loglevel error -y -start_number $((i*24+1)) -i "$W/f1/f_%03d.jpg" -frames:v 1 -vf "tile=6x4" -update 1 "$W/sheet_$i.jpg" || true
  i=$((i+1))
done
ffmpeg -i "$W/ref.mp4" -af silencedetect=noise=-35dB:d=0.3 -f null - 2>&1 | grep -oE "silence_(start|end): [0-9.]+" | paste - - > "$W/pauses.txt" || true
echo "sheets: $(ls $W/sheet_*.jpg | tr '\n' ' ')"; echo "pauses: $W/pauses.txt"
