#!/bin/sh
# Dos fragments amb la mateixa pregunta, sense alterar-ne el ritme.
set -eu
cd "$(dirname "$0")"
node pilot.cjs comparativa
ffmpeg -v error -y \
  -loop 1 -framerate 30 -t 1.6 -i build/cartell0.png \
  -ss 23.3 -t 16.3 -i ../../output/09-espais-cometes.mp4 \
  -loop 1 -framerate 30 -t 1.6 -i build/cartell1.png \
  -t 20 -i ../../output/09-espais-cometes-pilot.mp4 \
  -filter_complex '
  [0:v]format=yuv420p,setsar=1[v0];
  [1:v]format=yuv420p,setsar=1,fps=30[v1];
  [2:v]format=yuv420p,setsar=1[v2];
  [3:v]format=yuv420p,setsar=1,fps=30[v3];
  anullsrc=r=48000:cl=stereo:d=1.6,asplit=2[s0][s1];
  [1:a]loudnorm=I=-16:LRA=7:TP=-1.6,aresample=48000,afade=t=out:st=16.14:d=0.15[a1];
  [3:a]aresample=48000,afade=t=out:st=19.9:d=0.1[a3];
  [v0][s0][v1][a1][v2][s1][v3][a3]concat=n=4:v=1:a=1[v][a]' \
  -map '[v]' -map '[a]' -c:v libx264 -preset veryfast -crf 16 -c:a aac -b:a 192k -movflags +faststart output/comparativa.mp4
