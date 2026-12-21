# uso: capa.py quadro-final.png saida.jpg
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
q=Image.open(sys.argv[1]).convert('RGB');c=Image.new('RGB',(1920,1080),(0,0,0));c.paste(q,(400,0))
m=Image.new('L',(1920,1080),255);p=np.array(m).astype(float);p[:,:400]=0;p[:,400:560]=np.linspace(0,255,160);c=Image.composite(c,Image.new('RGB',c.size),Image.fromarray(p.astype('uint8')))
d=ImageDraw.Draw(c);F='../../tools/fontes/BarlowCondensed-Bold.ttf'
d.text((110,262),'MELHORES',font=ImageFont.truetype(F,218),fill='#FFD318')
d.text((110,462),'DO ANO',font=ImageFont.truetype(F,218),fill='#FFD318')
d.text((114,690),'2026',font=ImageFont.truetype(F,130),fill='#FFFFFF')
c.save(sys.argv[2],quality=92)
