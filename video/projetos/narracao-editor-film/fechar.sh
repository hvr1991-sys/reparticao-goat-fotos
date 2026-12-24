set -e -o pipefail
python3 mix.py; I="-f f32le -ar 48000 -ac 2 -i m.raw"
lu(){ ffmpeg -nostats "$@" -af ebur128 -f null - 2>&1 | awk '/ I:/{x=$2}END{print x}'; }
G=$(python3 -c "print(-14-($(lu $I)))")
for r in 1 2; do ffmpeg -v error -y $I -af "volume=${G}dB,aresample=192000,alimiter=limit=0.84:level=0:attack=3:release=60,aresample=48000" -c:a pcm_s24le fim.wav; L=$(lu -i fim.wav); echo "ganho $G -> $L"; G=$(python3 -c "print($G-14-($L))"); done
S=apresentacao-editor-goat-narrado
ffmpeg -v error -y -i bruto.mp4 -i fim.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart $S.mp4
ffmpeg -nostats -i $S.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E 'I:|Peak:'
ffprobe -v error -show_entries stream=codec_name,width,height,duration:format=size -of compact $S.mp4
for f in bruto.mp4 $S.mp4; do ffmpeg -v error -i $f -map 0:v -c copy -f md5 -; done
