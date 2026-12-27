#!/bin/bash
# Prepara os efeitos (banco video/sfx) no tamanho usado, com fade nas duas pontas, e mostra onde fica o pico de cada um
cd "$(dirname "$0")/.."; B=../../sfx; O=assets/sfx-limpo
p(){ ffmpeg -v error -y -ss "$3" -t "$4" -i "$(ls "$B"/*/"$1"_*yEditorPro.mp3 "$B"/*/*/"$1"_*yEditorPro.mp3 "$B"/*/"$1"_EditorPro.mp3 2>/dev/null|head -1)" -af "afade=t=in:d=0.012,afade=t=out:st=$(awk "BEGIN{print $4-$5}"):d=$5,aresample=48000" -ac 2 $O/$2.wav; }
p "Impacto Curto" abre 0 1.6 0.9 & p "Whoosh Swipe13" pano 0 0.8 0.2 & p "Papel Amassado2" papel 0 0.7 0.25 &
p "Whoosh Swipe9" troca 0 0.63 0.15 & p "Zoom Lente Camera9" lente 0 0.56 0.12 & p "Riser Ouro Curto" riser 0 2.79 0.12 &
p "Impacto Distorcido3" vira 0 2.2 1.2 & p "Whoosh Swipe5" nome 0 1.16 0.3 & p "Digital Camera3" foto 0 1.2 0.4 &
p "Whoosh Reverso" rev 0 2.26 0.1 & p "Cinematic Impacto7" grande 0 3.6 2.2 & p "Impacto Hit4" batida 0 1.2 0.7 &
p "Whoosh Swipe4" sobe 0 1.6 0.5 & p "Whoosh Metal Curto" fecho 0 1.8 0.8 &
p "Futurista Click4" selo 0 0.77 0.2 & p "Digital Camera5" foto2 0 1.2 0.4 & p "Zoom Lente Camera7" lente2 0 0.78 0.15 & p "HUD Boom" boom 0 3.6 2 & wait
