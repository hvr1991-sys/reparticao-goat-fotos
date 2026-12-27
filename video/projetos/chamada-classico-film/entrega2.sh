#!/bin/bash
# entrega.sh <pasta de trabalho> <saida.mp4>: som em -14 LUFS e duas passadas até 45 MB
T=$1; O=$2; D=30.6333
M=$(ffmpeg -hide_banner -i $T/mix2.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p'); v(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i $T/mix2.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=192000,alimiter=limit=0.72:attack=2:release=60:level=false,aresample=48000" $T/final.wav
V=$(python3 -c "print(min(11500,int(43*8*1024*1024/$D/1000-192)))"); C="-c:v libx264 -preset slow -b:v ${V}k -maxrate 14M -bufsize 18M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -passlogfile $T/pass"
ffmpeg -v error -y -i $T/mudo2.mkv $C -pass 1 -an -f null /dev/null
ffmpeg -v error -y -i $T/mudo2.mkv -i $T/final.wav $C -pass 2 -c:a aac -b:a 256k -movflags +faststart -shortest "$O"
ffmpeg -hide_banner -i "$O" -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:' | tail -2; ls -la "$O"
