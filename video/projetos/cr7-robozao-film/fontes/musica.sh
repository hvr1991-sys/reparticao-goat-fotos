#!/bin/bash
cd /home/user/reparticao-goat-fotos/video/projetos/cr7-robozao-film/assets/music
for t in $(seq 1 25); do
  for p in "fg|Future_Gladiator_(ISRC_USUAN1200051).mp3" "cr|Crusade_(ISRC_USUAN1100884).mp3"; do
    k=${p%%|*}; f=${p#*|}
    ffprobe -v error $k.mp3 >/dev/null 2>&1 && continue
    c=$(curl -s -L -A "GoatVideoBot/1.0" -o $k.mp3 -w "%{http_code}" "https://commons.wikimedia.org/wiki/Special:FilePath/$f")
    echo "t$t $k $c"; sleep 20
  done
  ffprobe -v error fg.mp3 >/dev/null 2>&1 && ffprobe -v error cr.mp3 >/dev/null 2>&1 && break
  sleep 60
done
echo FIM
