#!/bin/bash
# folha de contato por batidas: ./snap.sh saida.jpg b1 b2 ...  (4 processos)
HF="node $(ls -d /root/.claude/plugins/cache/hyperframes/hyperframes/*/ | tail -1)skills/hyperframes/scripts/plugin-cli.mjs"; O=$1; shift; D=$(mktemp -d); A=("$@"); N=${#A[@]}; P=4
for p in $(seq 0 $((P-1))); do L=""; for ((i=p;i<N;i+=P)); do L="$L,$(python3 -c "print(round(${A[$i]}*60/118,3))")"; done; [ -n "$L" ] && $HF snapshot --at "${L#,}" --no-end --keep -o "$D" >/dev/null 2>&1 & done; wait
python3 - "$D" "$O" "$@" <<'P'
import sys,glob
from PIL import Image,ImageDraw
D,O,*b=sys.argv[1:];c=4 if len(b)>9 else 3;w=1900//c;h=w*9//16;o=Image.new('RGB',(c*(w+6),-(-len(b)//c)*(h+6)),'#c33')
for i,x in enumerate(b):
    t=round(float(x)*60/118,3);f=f'{D}/at-{t:g}s.png'
    try:m=Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS)
    except Exception as e:print('falta',x,t);continue
    ImageDraw.Draw(m).text((6,4),x,fill='red');o.paste(m,((i%c)*(w+6),(i//c)*(h+6)))
o.save(O,quality=90)
P
rm -rf "$D"
