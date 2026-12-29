#!/usr/bin/env bash
# Letreiro por cima do vídeo do dono (ajuste 2): entra no quadro 88 (3 s e 16 quadros, 23,976 qps), quando corta para a câmera de dentro do gol.
# QPS=24000/1001 python3 render.py letra24.mov && bash aplicar.sh bruto.mp4 letra24.mov saida.mp4   (áudio original, sem mudar volume)
set -euo pipefail
Q=${QUADRO:-88}
F="[0:v]setpts=PTS-STARTPTS[b];[1:v]setpts=PTS-STARTPTS+$Q*1001/24000/TB[l];[b][l]overlay=eof_action=pass:format=auto,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709[v]"
V=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1" | awk '{print int(44.5*8*1024*1024/$1/1000-168)}'); [ "$V" -gt 9000 ] && V=9000
X="-c:v libx264 -preset slow -b:v ${V}k -maxrate 9M -bufsize 12M"
ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "$F" -map "[v]" $X -pass 1 -passlogfile "$3" -an -f null /dev/null
ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "$F" -map "[v]" -map 0:a $X -pass 2 -passlogfile "$3" -c:a aac -b:a 160k -movflags +faststart "$3"
