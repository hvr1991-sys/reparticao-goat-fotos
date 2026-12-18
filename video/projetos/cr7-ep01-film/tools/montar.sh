#!/bin/bash
# Monta o episódio: segmentos com cor + zoom discreto, concatena, letreiros e áudio.
set -e
VEST="eq=contrast=1.08:saturation=1.04:gamma=0.97,colorbalance=rs=-0.03:gs=-0.01:bs=0.05:rh=0.05:gh=0.025:bh=-0.04,vignette=angle=PI/5"
MAD="eq=contrast=1.04:saturation=1.03:gamma=1.0,colorbalance=rm=0.03:gm=0.01:bm=-0.03:rh=0.02:bh=-0.02,vignette=angle=PI/6"
UP="scale=1080:1920:flags=lanczos"
ZP(){ # zoom lento de 1 até $1 em $2 quadros
  echo "scale=2160:3840:flags=lanczos,zoompan=z='1+($1-1)*on/$2':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=24"; }
E="-an -c:v libx264 -crf 12 -preset medium -pix_fmt yuv420p -r 24"
mkdir -p work/seg
ffmpeg -v error -y -t 9.875 -i work/c_abertura.mp4 -vf "$VEST,tpad=stop_mode=add:stop_duration=0.875:color=black,unsharp=5:5:0.3" $E work/seg/0.mp4
ffmpeg -v error -y -i bruto/take_01.mp4 -vf "$(ZP 1.06 193),$VEST,unsharp=5:5:0.35" $E work/seg/1.mp4
ffmpeg -v error -y -ss 0.4 -i bruto/take_02.mp4 -t 9.64 -vf "$UP,$VEST,unsharp=5:5:0.35" $E work/seg/2.mp4
ffmpeg -v error -y -ss 0.5 -i work/c_take_03.mp4 -t 9.54 -vf "$VEST,unsharp=5:5:0.3" $E work/seg/3.mp4
ffmpeg -v error -y -ss 0.5 -i bruto/take_04.mp4 -t 9.54 -vf "$(ZP 1.05 229),$MAD,unsharp=5:5:0.35" $E work/seg/4.mp4
ffmpeg -v error -y -ss 0.6 -i bruto/take_05.mp4 -t 9.44 -vf "$UP,$MAD,unsharp=5:5:0.35" $E work/seg/5.mp4
ffmpeg -v error -y -t 9.35 -i work/c_take_06.mp4 -vf "$VEST,tpad=stop_mode=add:stop_duration=3.5:color=black,unsharp=5:5:0.3" $E work/seg/6.mp4
for i in 0 1 2 3 4 5 6; do echo "file 'seg/$i.mp4'"; done > work/lista.txt
ffmpeg -v error -y -f concat -safe 0 -i work/lista.txt -c copy work/base.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 work/base.mp4
