#!/bin/bash
# folha de contato: ./snap.sh saida.jpg t1 t2 ... (4 processos)
HF="$(cd ../../ && pwd)/node_modules/.bin/hyperframes"; O=$1; shift; D=$(mktemp -d); A=("$@"); P=4
for p in 0 1 2 3; do L=""; for ((i=p;i<${#A[@]};i+=P)); do L="$L,${A[$i]}"; done; [ -n "$L" ] && $HF snapshot --at "${L#,}" --no-end --keep -o "$D" >$D/log$p 2>&1 & done; wait
python3 - "$D" "$O" "$@" <<'P'
import sys
from PIL import Image,ImageDraw
D,O,*b=sys.argv[1:];c=min(7,len(b));w=270 if len(b)>8 else 460;h=w*16//9;o=Image.new('RGB',(c*(w+6),-(-len(b)//c)*(h+6)),'#c33')
for i,x in enumerate(b):
    try:m=Image.open(f'{D}/at-{float(x):g}s.png').convert('RGB').resize((w,h),Image.LANCZOS)
    except Exception as e:print('falta',x,e);continue
    ImageDraw.Draw(m).text((6,4),x,fill='red');o.paste(m,((i%c)*(w+6),(i//c)*(h+6)))
o.save(O,quality=88)
P
rm -rf "$D"
