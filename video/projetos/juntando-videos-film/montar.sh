#!/bin/bash
# uso: bash montar.sh a.mp4 b.mp4 saida.mp4
set -e
A=$1; B=$2; OUT=$3; DUR=279.51
V=$(python3 -c "print(int(45*8*1024*1024/$DUR/1000-192))")
FC="[0:a]afade=t=out:st=142.45:d=0.05[a0];[1:a]afade=t=in:d=0.02[a1];[0:v]fps=30[v0];[1:v]fps=30[v1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a];[a]loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=-15.63:measured_TP=-0.63:measured_LRA=8.90:measured_thresh=-26.11:offset=-0.75:linear=true,aresample=48000[an]"
ffmpeg -y -i "$A" -i "$B" -filter_complex "$FC" -map "[v]" -map "[an]" -c:v libx264 -preset slow -b:v ${V}k -maxrate 9M -bufsize 12M -pix_fmt yuv420p -pass 1 -an -f mp4 /dev/null
ffmpeg -y -i "$A" -i "$B" -filter_complex "$FC" -map "[v]" -map "[an]" -c:v libx264 -preset slow -b:v ${V}k -maxrate 9M -bufsize 12M -pix_fmt yuv420p -pass 2 -c:a aac -b:a 192k -movflags +faststart "$OUT"
