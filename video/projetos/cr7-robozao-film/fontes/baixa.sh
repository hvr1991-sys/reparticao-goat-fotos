#!/bin/bash
# baixa do Wikimedia com pausa longa (429)
cd "$(dirname "$0")"
for rodada in 1 2 3 4 5 6 7 8; do
  falta=0
  while IFS='|' read k f; do
    [ -s $k.jpg ] && identify $k.jpg >/dev/null 2>&1 && continue
    rm -f $k.jpg
    enc=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$f")
    c=$(curl -s -L -A "GoatVideoBot/1.0" -o $k.jpg -w "%{http_code}" "https://commons.wikimedia.org/wiki/Special:FilePath/$enc")
    echo "r$rodada $k $c"
    [ "$c" = 200 ] || { rm -f $k.jpg; falta=1; sleep 40; }
    sleep 4
  done < lista.txt
  [ $falta = 0 ] && break
  sleep 60
done
echo FIM
