#!/usr/bin/env bash
# Ajuste 2 (v3): os últimos ~4 s do vídeo editado vão também para o começo, como gancho curioso.
# O trecho começa em 55,97 s (pausa entre "Tudo aí dá pra fazer." e "Eu estava pensando só..."),
# para não cortar nenhuma fala, e vai até o fim (60,1 s, com o "ELIMINADO TAMBÉM").
# Ajuste 3 (v4): sem pausa entre o gancho e o começo real. O gancho termina em 58,8 s, logo depois do
# "ELIMINADO TAMBÉM" (sem o quadro congelado do fim), com fade de 0,35 s no som; o começo real entra em 0,15 s,
# colado no "JOGO" (0,28 s).
# Uso: render do index.html em out/v2-render.mp4 e depois  bash gancho-final.sh
set -euo pipefail
cd "$(dirname "$0")/out"
A=55.97; D=60.1; G=58.8; I=0.15; N=jogo-dos-10-segundos-v4.mp4
FO=$(python3 -c "print(round($G-$A-0.35,3))")
F="[0:v]trim=$A:$G,setpts=PTS-STARTPTS[v0];[0:a]atrim=$A:$G,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=$FO:d=0.35[a0];"
F+="[0:v]trim=$I:$D,setpts=PTS-STARTPTS[v1];[0:a]atrim=$I:$D,asetpts=PTS-STARTPTS,afade=t=in:d=0.02[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]"
ffmpeg -y -v error -i v2-render.mp4 -filter_complex "$F" -map "[v]" -map "[a]" -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p -c:a pcm_s16le junto.mkv
# −14 LUFS em duas passadas
J=$(ffmpeg -hide_banner -i junto.mkv -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
LN="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true"
ffmpeg -y -v error -i junto.mkv -af "$LN,volume=1.2dB,alimiter=limit=0.84:level=disabled,aresample=48000" -c:a pcm_s16le -vn audio.wav
# entrega ≤45 MB, H.264 duas passadas
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 junto.mkv)
V=$(python3 -c "print(int(45*8*1024*1024/$DUR/1000-192))")
ffmpeg -y -v error -i junto.mkv -an -c:v libx264 -preset slow -b:v ${V}k -maxrate 9M -bufsize 12M -pix_fmt yuv420p -pass 1 -passlogfile p2 -f mp4 /dev/null
ffmpeg -y -v error -i junto.mkv -i audio.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v ${V}k -maxrate 9M -bufsize 12M -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -pass 2 -passlogfile p2 -c:a aac -b:a 192k -movflags +faststart "$N"
ls -la "$N"
