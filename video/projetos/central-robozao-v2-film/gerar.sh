#!/usr/bin/env bash
# Gera a vinheta (~1 min): prep.py só é preciso se trocar as fotos.
set -e; cd "$(dirname "$0")"; python3 trilha.py & SUB=8 node render.js video x 60; wait
ffmpeg -v error -y -framerate 60 -i fr/%04d.jpg -i som.wav -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset slow -crf 15 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -movflags +faststart central-do-robozao-v2.mp4; rm -rf fr
