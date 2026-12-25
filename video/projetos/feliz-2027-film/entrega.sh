#!/bin/bash
# entrega.sh bruto.mp4 saida.mp4 : junta o som (−14 LUFS, pico −1 dB) e comprime abaixo de 45 MB
D=$(dirname "$0"); ffmpeg -v error -y -i "$1" -i "$D/som.wav" -af "volume=${G:-1.9}dB,aresample=192000,alimiter=limit=0.86:attack=2:release=60:level=0,aresample=48000" -c:v libx264 -preset slow -crf 16 -maxrate 19M -bufsize 24M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart "$2"
