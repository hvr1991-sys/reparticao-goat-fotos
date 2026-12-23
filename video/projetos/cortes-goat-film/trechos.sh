#!/bin/bash
# Recorta os trechos usados. Uso: ./trechos.sh <pasta com cr7.mp4 mane.mp4 toney.mp4 manual.mp4> <pasta com cr7-v.mp4 mane-v.mp4 toney-v.mp4 taca-v.mp4, os verticais do próprio motor>
# Os verticais saem de cortes que começam em: cr7 40 s, mane 36 s, toney 5 s, taca (manual) 22 s.
set -e; H=$1; V=$2; O=assets/video; mkdir -p $O; E="-an -c:v libx264 -preset veryfast -crf 17 -g 15 -pix_fmt yuv420p -r 30"
c(){ ffmpeg -v error -y -ss $2 -t $3 -i "$1" -vf "${5:+$5,}scale=$4:-2:flags=lanczos" $E $O/$6.mp4; }
c $H/cr7.mp4 46.6 8 1280 "" ao & c $H/cr7.mp4 53.6 7.6 1542 "crop=514:50:38:60" placar & c $H/cr7.mp4 53 7.4 1920 "" cel & wait
# o mesmo filme deitado e em pé: 5 s seguindo a bola e 11,8 s seguindo o rosto
ffmpeg -v error -y -ss 40.6 -t 5 -i $H/mane.mp4 -ss 31 -t 11.8 -i $H/manual.mp4 -filter_complex "[0:v]fps=30[a];[1:v]fps=30[b];[a][b]concat=n=2" $E $O/hz.mp4 &
ffmpeg -v error -y -ss 4.6 -t 5 -i $V/mane-v.mp4 -ss 9 -t 11.8 -i $V/taca-v.mp4 -filter_complex "[0:v]fps=30[a];[1:v]fps=30[b];[a][b]concat=n=2,scale=608:-2" $E $O/vt.mp4 & wait
c $V/toney-v.mp4 0.7 4.2 640 "" t1 & ffmpeg -v error -y -ss 15.45 -t 1.75 -i $V/mane-v.mp4 -vf "setpts=2.4*PTS,scale=640:-2" $E $O/t2.mp4 & c $V/taca-v.mp4 21.6 4.2 640 "" t3 & wait
c $H/cr7.mp4 53 6 640 "" tgh & ffmpeg -v error -y -ss 14.7 -t 2.2 -i $V/cr7-v.mp4 -ss 18.8 -t 3.1 -i $V/cr7-v.mp4 -filter_complex "[0:v][1:v]concat=n=2,scale=360:-2" $E $O/tgv.mp4 & c $H/toney.mp4 12.6 4 640 "" m1 & c $H/placar.mp4 36 4 640 "" m2 & c $H/mane.mp4 49.4 4 640 "" m3 & c $V/taca-v.mp4 14 7 480 "" ed & wait
