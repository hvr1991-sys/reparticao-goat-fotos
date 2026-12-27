#!/bin/bash
# monta.sh <pasta-do-estudo> <trabalho> <saida.mp4> : desenha, faz o som e junta em -14 LUFS (1080x1920, 24 q/s, desenho em 2s)
set -e; A=$(cd "$(dirname "$0")"; pwd); PY=${PY:-python3}; rm -rf "$2/q"; mkdir -p "$2"
$PY $A/filme.py "$1" "$2/q" & $PY $A/som.py "$2/som.wav"; wait
L="loudnorm=I=-14:TP=-1.2:LRA=11"; M=$(ffmpeg -hide_banner -i "$2/som.wav" -af $L:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | jq -r .$1; }
ffmpeg -v error -y -framerate 12 -i "$2/q/%04d.png" -i "$2/som.wav" -filter_complex "[0:v]fps=24,format=yuv420p,scale=out_color_matrix=bt709:out_range=tv[v];[1:a]$L:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000[a]" -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 14 -maxrate 13M -bufsize 20M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest "$3"
