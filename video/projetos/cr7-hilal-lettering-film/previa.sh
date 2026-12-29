#!/usr/bin/env bash
# Prévia do painel para MOV transparente: quadriculado (nunca cor lisa, que parece fundo do letreiro).
# Uso: bash previa.sh letreiro.mov previa.mp4
set -euo pipefail
F=$(fc-match -f '%{file}' 'sans:bold')
ffmpeg -v error -y -f lavfi -i "color=gray:s=1920x1080:r=30,format=gray,geq=lum='if(mod(floor(X/60)+floor(Y/60),2),150,190)'" -i "$1" -filter_complex \
"[0:v]format=yuv444p[f];[f][1:v]overlay=shortest=1:format=auto,drawbox=x=0:y=1000:w=1920:h=80:color=black:t=fill,drawtext=fontfile=$F:text='PRÉVIA · o quadriculado é a parte transparente e não aparece no MOV baixado':fontcolor=white:fontsize=36:x=(w-tw)/2:y=1022,format=yuv420p[v]" \
-map "[v]" -an -c:v libx264 -preset slow -crf 20 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart "$2"
