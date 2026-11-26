#!/usr/bin/env bash
# Usage: mux.sh <silent.mp4> <voice(audio or video file)> <out.mp4> <total_seconds> <boom.wav> [hit_seconds...]
# Mixes the voice with impact hits at the given times, normalises to -14 LUFS (TikTok/Reels), muxes.
set -euo pipefail
SIL="$1"; VOICE="$2"; OUT="$3"; T="$4"; BOOM="$5"; shift 5
ins=(-i "$VOICE"); fc="[0:a]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:$T[v];"; mix="[v]"; n=1
for h in "$@"; do ms=$(python3 -c "print(int(float('$h')*1000))"); ins+=(-i "$BOOM"); fc+="[$n]adelay=$ms|$ms,volume=0.4[h$n];"; mix+="[h$n]"; n=$((n+1)); done
fc+="${mix}amix=inputs=$n:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5[a]"
ffmpeg -loglevel error -y "${ins[@]}" -filter_complex "$fc" -map "[a]" -ar 44100 /tmp/kg_mix.wav
ffmpeg -loglevel error -y -i "$SIL" -i /tmp/kg_mix.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of compact "$OUT"
