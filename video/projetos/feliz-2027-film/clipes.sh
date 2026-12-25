#!/bin/bash
# clipes.sh <pasta com g990.mp4 g991.mp4 dezessete.mp4 fab.mp4> : gera quadros/000.jpg…089.jpg (3 s, 30 fps; 1 s por gol: finalização acelerada + comemoração)
# Fontes (X, baixadas pela api.fxtwitter.com/<perfil>/status/<id>): g990 AlNassrFC_EN 2133279744607371620 · g991 AlNassrFC_EN 2133282261349106018
#   dezessete AlNassrFC 2133660868500238672 · fab FabrizioRomano 2135793733509521491 (vídeo de @Rtiban1)
V=$(realpath "$1"); cd "$(dirname "$0")"; rm -rf quadros; mkdir quadros; T=$(mktemp -d)
c(){ # n arquivo início trecho quadros filtro
  ffmpeg -v error -y -ss $3 -t $4 -i "$V/$2.mp4" -an -vf "$6,setpts=(PTS-STARTPTS)*$5/30/$4,fps=30,scale=1080:1920:flags=lanczos,setsar=1,eq=contrast=1.05:saturation=1.05" -frames:v $5 -q:v 2 $T/$1-%03d.jpg & }
L="delogo=x=1050:y=278:w=184:h=184"; L2="delogo=x=875:y=232:w=153:h=153"
c 1 g990 84.22 1.5 19 "$L"
c 2 g990 ${C990:-97.33} 0.37 11 "$L"
c 3 g991 59.7 1.95 19 "$L"
c 4 dezessete 13.12 0.5 11 "$L2,crop=700:1244:190:190"
c 5 fab 0.36 1.02 19 "crop=674:1198:${X5:-30}:0"
c 6 fab 6.82 0.4 11 "crop=658:1170:${X6:-310}:30"
wait; i=0; for f in $T/*.jpg; do mv $f quadros/$(printf %03d $i).jpg; i=$((i+1)); done; echo $i quadros
