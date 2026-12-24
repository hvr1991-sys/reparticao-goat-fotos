#!/bin/bash
# junta imagem e som e comprime em duas passadas (até 45 MB): ./entrega.sh nome
set -e; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 mudo.mp4); V=$(python3 -c "print(min(9000,int(45*8*1024*1024/$D/1000-192)-120))")
X="-c:v libx264 -preset slow -b:v ${V}k -maxrate 9M -bufsize 12M -pix_fmt yuv420p"
ffmpeg -v error -y -i mudo.mp4 $X -pass 1 -an -f null /dev/null
ffmpeg -v error -y -i mudo.mp4 -i som.wav -map 0:v -map 1:a $X -pass 2 -c:a aac -b:a 192k -shortest -movflags +faststart $1.mp4
rm -f ffmpeg2pass*; ls -la $1.mp4
