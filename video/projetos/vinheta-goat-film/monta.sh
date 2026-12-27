#!/bin/bash
# monta.sh <quadros ou vídeo pronto.mp4> <som.wav> <saida.mp4> : −14 LUFS em duas passadas, Full HD, qualidade alta (vinheta curta, bem abaixo de 45 MB)
set -e
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; F="acompressor=threshold=-16dB:ratio=3:attack=4:release=90:makeup=2"
J=$(ffmpeg -hide_banner -nostats -i "$2" -af "$F,loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
v(){ echo "$J" | jq -r ".$1"; }
G=$(python3 -c "print(-14-($(v input_i)))")
ffmpeg -v error -y -i "$2" -af "$F,volume=${G}dB,aresample=192000,alimiter=limit=0.86:attack=2:release=40:level=0,aresample=48000" "$T/a.wav"
G2=$(ffmpeg -hide_banner -nostats -i "$T/a.wav" -af ebur128 -f null - 2>&1 | awk '/I:/{x=$2}END{print -14-x}')
ffmpeg -v error -y -i "$T/a.wav" -af "volume=${G2}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=40:level=0,aresample=48000" "$T/b.wav"
if [ -f "$1" ]; then  # só trocar o som: a imagem é copiada sem recomprimir
  ffmpeg -v error -y -i "$1" -i "$T/b.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest "$3"; exit; fi
ffmpeg -v error -y -framerate 30 -start_number 0 -i "$1/%04d.png" -i "$T/b.wav" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 12 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart -shortest "$3"
