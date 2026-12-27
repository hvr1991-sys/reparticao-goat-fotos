"""Capa: o Cris da cabeçada em constelação, com o título. python3 capa.py saida.jpg"""
import sys; SAIDA=sys.argv[1]; sys.argv=[sys.argv[0],'/tmp']
from filme import *
from PIL import Image, ImageDraw, ImageFont
F=Folha(7); d,T,S=arranjo(); z=.80; V=lambda p:(p-np.array([W/2,1010]))*z+[W/2,800]
T2=Tr(T.s*z,(T.dx-W/2)*z+W/2,(T.dy-1010)*z+800); S={k:V(v) for k,v in S.items()}
final(F,40,S,d,T2); estrelas(F,0,S,True); im=Image.fromarray(F.sai(papel(3))[...,::-1])
D=ImageDraw.Draw(im); fnt=lambda n:ImageFont.truetype(AQ+'/../cr7-988-film/assets/fonts/BarlowCondensed-Bold.woff2',n)
t='A CABEÇADA DA COPA'; n=190
while D.textlength(t,font=fnt(n))>860: n-=2
b=D.textbbox((W/2,1440),t,font=fnt(n),anchor='mm'); D.rectangle((b[0]-36,b[1]-28,b[2]+36,b[3]+28),fill=(11,11,11)); D.text((W/2,1440),t,font=fnt(n),anchor='mm',fill=(255,211,24))
m=Image.fromarray(cv2.cvtColor(MOSCA,cv2.COLOR_BGRA2RGBA)); m=m.resize((150,int(m.height*150/m.width))); im.paste(m,(W-206,150),m); im.save(SAIDA,quality=93)
