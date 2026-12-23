#!/bin/bash
# Recorta os trechos usados. Uso: ./trechos.sh supercopa2.mp4 supercopa.mp4 cr7.mp4 giro.mp4
set -e; S2=$1; S1=$2; C7=$3; G=$4; O=assets/video; mkdir -p $O; E="-an -c:v libx264 -preset fast -crf 17 -g 15 -pix_fmt yuv420p -r 30"
c(){ ffmpeg -v error -y -ss $2 -t $3 -i "$1" -vf "scale=$4:-2" $E $O/$5.mp4; }
c "$S2" 15 5.6 600 c1; c "$C7" 4 5.6 600 c2; c "$G" 3 5.6 600 c3; c "$S2" 15 13 720 prev; c "$S1" 15 4.2 660 t1; c "$C7" 17.5 4.2 660 t2; c "$S2" 41.5 6.2 600 fim
c "$S2" 34.6 8.5 480 tj1; c "$S2" 24.9 5.6 480 tj2; c "$S2" 22.4 8.4 480 tj3; c "$S2" 7 5.6 480 tj4
ffmpeg -v error -y -ss 33.16 -t 1.36 -i "$S2" -vf "crop=1080:608:0:680,minterpolate=fps=72:mi_mode=mci:mc_mode=obmc,setpts=2.4*PTS,tpad=stop_mode=clone:stop_duration=3" $E $O/enq.mp4
# lance: 0,45 s correndo, 3,2 s congelado, resto na metade da velocidade
Z="crop=1080:608:0:680,scale=1920:1080:flags=lanczos,unsharp=5:5:.6"
ffmpeg -v error -y -ss 33.6 -t 0.93 -i "$S2" -filter_complex "[0:v]$Z,fps=30,split=3[a][b][c];[a]trim=0:0.45,setpts=PTS-STARTPTS[a1];[b]trim=0.45:0.49,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=3.17[b1];[c]trim=0.45:0.93,setpts=2*(PTS-STARTPTS),tpad=stop_mode=clone:stop_duration=3.4[c1];[a1][b1][c1]concat=n=3" $E $O/lance.mp4
