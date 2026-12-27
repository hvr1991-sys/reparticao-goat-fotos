#!/bin/bash
# folha de contato por segundos: ./snap.sh saida.jpg t1 t2 ...
HF=../../node_modules/.bin/hyperframes; O=$1; shift; D=$(mktemp -d); A=("$@"); N=${#A[@]}; P=4
for p in $(seq 0 $((P-1))); do L=""; for ((i=p;i<N;i+=P)); do L="$L,${A[$i]}"; done; [ -n "$L" ] && $HF snapshot --at "${L#,}" --no-end --keep -o "$D" >$D/$p.log 2>&1 & done; wait
python3 - "$D" "$O" "$@" <<'P'
import sys
from PIL import Image,ImageDraw
D,O,*b=sys.argv[1:];c=7;w=280;h=498;o=Image.new('RGB',(c*(w+6),-(-len(b)//c)*(h+6)),'#c33')
for i,x in enumerate(b):
    try:m=Image.open(f'{D}/at-{float(x):g}s.png').convert('RGB').resize((w,h),1)
    except Exception as e:print('falta',x,e);continue
    ImageDraw.Draw(m).text((6,4),x,fill='red');o.paste(m,((i%c)*(w+6),(i//c)*(h+6)))
o.save(O,quality=90)
P
ls $D | head -3; tail -3 $D/0.log; rm -rf "$D"
