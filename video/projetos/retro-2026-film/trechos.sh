#!/bin/bash
# Recorta os pedaços usados (sem a tarja e o logo queimados na imagem). Brutos: assets/brutos/01.mp4 … 12.mp4 (Reels do canal, na ordem do ajuste).
set -e; cd "$(dirname "$0")"; B=assets/brutos; O=assets/video
c(){ # nome bruto ini dur w:h:x:y largura [velocidade]
  ffmpeg -v error -y -ss $3 -t $4 -i $B/$2.mp4 -an -vf "crop=$5,scale=$6:-2:flags=lanczos,setpts=(PTS-STARTPTS)/${7:-1},fps=30" -c:v libx264 -preset fast -crf 16 -g 10 -pix_fmt yuv420p $O/$1.mp4; }
c trav 08 0.55 3.4 1080:880:0:345 940 & c travf 08 24.0 2.8 1080:880:0:345 940 & c anul 07 23.6 3.3 1080:1100:0:300 900 &
c pen 03 9.8 9 1080:1100:0:262 940 & wait
c mane 04 9.3 9 1080:1100:0:262 940 & c tche 05 3.9 5 800:900:35:60 800 & c gal 06 3.7 6.4 1080:960:0:262 940 & c juv1 09 12.42 3 830:850:0:240 940 .85 & wait
c juv2 09 1.45 4.2 830:850:0:375 940 & c ham1 11 5.7 3.2 1080:700:0:420 900 & c elv1 11 31.0 2.6 1080:700:0:520 900 & c ham2 11 13.6 4 1080:700:0:270 900 & wait
c elv2 11 35.4 3.6 1080:700:0:600 900 & c frei 12 6.3 5.6 1080:1150:0:300 940 & c mini1 10 1.0 3.2 800:800:140:400 840 & c mini2 10 9.0 3.6 1080:1080:0:300 840 & wait
c gal2 06 19.4 2.8 1080:1000:0:330 940 & c filho 02 28 8 790:545:45:90 860 & c irmao 01 17 7 1020:1240:60:130 800 & wait
