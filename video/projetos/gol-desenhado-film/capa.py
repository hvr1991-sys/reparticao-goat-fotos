"""Capa: a constelação do Cris com o título do canal. python3 capa.py <pasta-do-estudo> saida.jpg"""
import sys; SAIDA=sys.argv[2]; sys.argv=[sys.argv[0],sys.argv[1],'/tmp']
import filme as f; from filme import *
from PIL import Image, ImageDraw, ImageFont
G=pickle.load(open(sys.argv[1]+'/gente.pkl','rb')); F=Folha(7); d,T,S=arranjo(G)
class Sobe:
    s=T.s*.86
    def __call__(s,p): return (T(p)-[W/2,960])*.86+[W/2,820]
T2=Sobe(); S={k:(v-[W/2,960])*.86+[W/2,820] for k,v in S.items()}
final(F,40,G,S,d,T2); estrelas(F,0,G,S,True); im=F.sai(papel(3)); im=Image.fromarray(im[...,::-1])
fonte=sys.path[0]+'/../cr7-988-film/assets/fonts/BarlowCondensed-Bold.woff2'
D=ImageDraw.Draw(im); 
def fnt(n): return ImageFont.truetype(fonte,n)
t='GOL ANTOLÓGICO'; n=170
while D.textlength(t,font=fnt(n))>900: n-=2
w=D.textlength(t,font=fnt(n)); b=D.textbbox((W/2,1420),t,font=fnt(n),anchor='mm'); D.rectangle((b[0]-36,b[1]-28,b[2]+36,b[3]+28),fill=(11,11,11)); D.text((W/2,1420),t,font=fnt(n),anchor='mm',fill=(255,211,24))
m=Image.fromarray(cv2.cvtColor(MOSCA,cv2.COLOR_BGRA2RGBA)); m=m.resize((150,int(m.height*150/m.width))); 
im.paste(m,(W-206,150),m); im.save(SAIDA,quality=93)
