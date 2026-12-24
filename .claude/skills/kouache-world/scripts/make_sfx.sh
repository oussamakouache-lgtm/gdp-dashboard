#!/usr/bin/env bash
# Usage: make_sfx.sh <outdir>   -> boom.wav (impact hit), tick.wav (12 s clock ticks)
set -euo pipefail
O="$1"; mkdir -p "$O"; SR=44100
ffmpeg -loglevel error -y -f lavfi -i "aevalsrc='0.9*sin(2*PI*(42+60*exp(-t*9))*t)*exp(-t*2.6)+0.15*(random(0)-0.5)*exp(-t*25)':s=$SR:d=2.5" -af lowpass=f=400 -ac 2 "$O/boom.wav"
ffmpeg -loglevel error -y -f lavfi -i "aevalsrc='0.12*sin(2*PI*1800*t)*exp(-mod(t,0.6)*180)*min(1,t/1)*min(1,(12-t)/1)':s=$SR:d=12" -ac 2 "$O/tick.wav"
# Music beds (only when the voiceover has no music of its own). D = seconds.
# tense:    aevalsrc='(0.16*sin(2*PI*55*t)+0.09*sin(2*PI*82.41*t)*(0.6+0.4*sin(2*PI*0.2*t))+0.05*sin(2*PI*110*t+sin(2*PI*0.3*t)))*min(1,t/3)' , -af "lowpass=f=900,aecho=0.6:0.5:180:0.35"
# inspiring: aevalsrc='(0.07*sin(2*PI*130.81*t)+0.06*sin(2*PI*164.81*t)+0.055*sin(2*PI*196*t)+0.04*sin(2*PI*261.63*t)+0.12*sin(2*PI*65.41*t))*(0.7+0.3*sin(2*PI*0.25*t))*min(1,t/4)' , -af "aecho=0.7:0.6:250|500:0.4|0.25"
echo "ok: $O/boom.wav $O/tick.wav"
