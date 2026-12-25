#!/bin/bash
# mix.sh video.mp4 saida.mp4 : troca só o som (imagem copiada sem recomprimir), −14 LUFS
D=$(dirname "$0"); ffmpeg -v error -y -i "$1" -i "$D/som.wav" -map 0:v -map 1:a -af "volume=${G:-0}dB,aresample=192000,alimiter=limit=0.86:attack=2:release=60:level=0,aresample=48000" -c:v copy -c:a aac -b:a 256k -movflags +faststart "$2"
