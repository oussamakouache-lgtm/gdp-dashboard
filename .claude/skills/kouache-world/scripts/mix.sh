#!/usr/bin/env bash
# Usage: mix.sh <silent.mp4> <voice.mp3> <out.mp4> <total_s> <turn_s> [hit_s ...]
# Kouache World sound: voice on top; music bed at 0.2 = tense drone until <turn_s>, then a warm
# hopeful chord pad; soft impact hits at the given seconds; loudness -14 LUFS (TikTok/Reels).
set -euo pipefail
SIL="$1"; VO="$2"; OUT="$3"; T="$4"; TURN="$5"; shift 5
D=$(mktemp -d); SR=44100; HERE="$(cd "$(dirname "$0")" && pwd)"
bash "$HERE/make_sfx.sh" "$D" >/dev/null
A=$(python3 -c "print($TURN+4)"); B=$(python3 -c "print($T-$TURN+1)")
ffmpeg -loglevel error -y -f lavfi -i "aevalsrc='(0.16*sin(2*PI*55*t)+0.09*sin(2*PI*82.41*t)*(0.6+0.4*sin(2*PI*0.2*t))+0.05*sin(2*PI*110*t+sin(2*PI*0.3*t)))*min(1,t/2)*if(gt(t,$TURN),max(0,($A-t)/4),1)':s=$SR:d=$A" -af "lowpass=f=900,aecho=0.6:0.5:180:0.35" -ac 2 "$D/a.wav"
ffmpeg -loglevel error -y -f lavfi -i "aevalsrc='(0.07*sin(2*PI*130.81*t)+0.06*sin(2*PI*164.81*t)+0.055*sin(2*PI*196*t)+0.04*sin(2*PI*261.63*t)+0.12*sin(2*PI*65.41*t))*(0.7+0.3*sin(2*PI*0.25*t))*min(1,t/3)*min(1,($B-t)/4)':s=$SR:d=$B" -af "aecho=0.7:0.6:250|500:0.4|0.25" -ac 2 "$D/b.wav"
ins=(-i "$D/a.wav" -i "$D/b.wav" -i "$VO"); ms=$(python3 -c "print(int(($TURN-1)*1000))")
fc="[1]adelay=$ms|$ms[b];[0][b]amix=inputs=2:normalize=0,volume=0.2[m];[2]aresample=$SR,aformat=channel_layouts=stereo,apad,atrim=0:$T[v];"; mix="[v][m]"; n=3
for h in "$@"; do m=$(python3 -c "print(int(float('$h')*1000))"); ins+=(-i "$D/boom.wav"); fc+="[$n]adelay=$m|$m,volume=0.42[h$n];"; mix+="[h$n]"; n=$((n+1)); done
k=$((n-1)); fc+="${mix}amix=inputs=$k:normalize=0,apad,atrim=0:$T,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5[a]"
ffmpeg -loglevel error -y "${ins[@]}" -filter_complex "$fc" -map "[a]" -ar $SR "$D/mix.wav"
ffmpeg -loglevel error -y -i "$SIL" -i "$D/mix.wav" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of compact "$OUT"; rm -rf "$D"
