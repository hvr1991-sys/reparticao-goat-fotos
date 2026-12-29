"""Texturas dos telões e o recorte do Cristiano. Fotos oficiais do banco fotos/ (créditos em CREDITOS.md)."""
import os, numpy as np, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
A=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(A+'/../../..'); T=A+'/assets/tex/'
Y=(255,212,0); W=(245,245,240); K=(6,6,7)
FB=lambda s:ImageFont.truetype(A+'/assets/fonts/BarlowCondensed-Bold.ttf',s)
FL=lambda s:ImageFont.truetype(A+'/assets/fonts/BarlowCondensed-SemiBold.ttf',s)
random.seed(7); np.random.seed(7)
def foto(f,box=None): 
    im=Image.open(R+'/'+f).convert('RGB'); return im.crop(box) if box else im
def grade(im,c=1.15,s=.85):
    """fotos numa cor só: quentes, contrastadas, com o amarelo da camisa vivo"""
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(s)).enhance(c); return im
def moldura(im,tit,sub=''):
    w,h=im.size; d=ImageDraw.Draw(im)
    d.rectangle([0,0,w-1,h-1],outline=Y,width=6)
    for x,y,a,b in((24,24,1,1),(w-24,24,-1,1),(24,h-24,1,-1),(w-24,h-24,-1,-1)):
        d.line([x,y,x+a*70,y],fill=W,width=6); d.line([x,y,x,y+b*70],fill=W,width=6)
    if tit:
        f=FB(64); tw=d.textlength(tit,font=f); d.rectangle([40,h-122,40+tw+44,h-40],fill=Y); d.text((62,h-81),tit,font=f,fill=K,anchor='lm')
    if sub: d.text((w-46,h-78),sub,font=FL(46),fill=W,anchor='rm')
    return im
def cobre(im,w,h,c=(.5,.4)): return ImageOps.fit(im,(w,h),Image.LANCZOS,centering=c)
S='fotos/90ba0dee-0846-45cd-9f01-1694ec9f855f-j82/'
moldura(grade(cobre(foto(S+'1.png'),1600,900)),'ALVO CR7','PROTOCOLO CR7').save(T+'f1.png')
moldura(grade(cobre(foto('fotos/966ec351-ba52-4336-8be5-ca729524b3db-j168/2.png'),1600,900)),'ROBOZÃO','AO VIVO').save(T+'f2.png')
moldura(grade(cobre(foto('fotos/966ec351-ba52-4336-8be5-ca729524b3db-j203/1.png'),1600,900)),'COMEMORAÇÃO','CAM 07').save(T+'f3.png')
# rosto de perto (metade direita da arte da liga, sem os outros jogadores)
r=foto('fotos/01737ba0-b68b-415a-b542-779f132a0f88-j44/1.png',(1325,0,1920,1000))
moldura(grade(cobre(r,900,1500,(.6,.3)),1.2,.6),'IDENTIFICADO').save(T+'f4.png')
for n in 'abc':
    im=Image.new('RGB',(900,1500),(10,10,11)); d=ImageDraw.Draw(im)
    for i in range(0,1500,50): d.line([0,i,900,i],fill=(34,31,14),width=2)
    for i in range(0,900,50): d.line([i,0,i,1500],fill=(34,31,14),width=2)
    c=Image.open(R+f'/video/projetos/cr7-988-film/assets/img/cr7-{n}.png').convert('RGBA'); k=1.55
    c=c.crop((0,0,c.width,960)); c=c.resize((int(c.width*k),int(c.height*k)),Image.LANCZOS)
    im.paste(c,((900-c.width)//2,70),c); d=ImageDraw.Draw(im)
    for y in(330,620,900): d.line([40,y,170,y],fill=Y,width=5); d.ellipse([165,y-11,187,y+11],outline=Y,width=5)
    moldura(im,{'a':'CR7','b':'1,87 M','c':'CAMISA 7'}[n]).save(T+f'p{n}.png')
# campo + mapa de calor
def campo(w=1600,h=1000):
    im=Image.new('RGB',(w,h),(9,9,10)); d=ImageDraw.Draw(im); m=60; L=(150,146,130)
    d.rectangle([m,m,w-m,h-m],outline=L,width=5); d.line([w/2,m,w/2,h-m],fill=L,width=5); d.ellipse([w/2-130,h/2-130,w/2+130,h/2+130],outline=L,width=5)
    for s in(0,1):
        for a,b in((230,260),(90,130)):
            d.rectangle([m if s==0 else w-m-a,h/2-b,m+a if s==0 else w-m,h/2+b],outline=L,width=5)
    return im
im=campo(); yy,xx=np.mgrid[0:1000,0:1600]; H=np.zeros((1000,1600))
for x,y,s,a in[(1330,480,110,1),(1210,390,120,.8),(1150,640,130,.6),(1000,300,150,.55),(900,240,120,.4),(1420,560,70,.8),(760,420,150,.3)]: H+=a*np.exp(-((xx-x)**2+(yy-y)**2)/(2*s*s))
H=np.clip(H/H.max()*1.05,0,1)[...,None]; c1=np.array([120,60,0]);c2=np.array(Y);c3=np.array([255,255,235])
cor=np.where(H<.5,c1+(c2-c1)*H*2,c2+(c3-c2)*(H-.5)*2); al=np.clip(H*1.5-.12,0,.95)
moldura(Image.fromarray((np.array(im)*(1-al)+cor*al).clip(0,255).astype('uint8')),'MAPA DE CALOR').save(T+'calor.png')
# trajetórias de finalização rumo ao gol
im=Image.new('RGB',(1600,1000),(9,9,10)); d=ImageDraw.Draw(im); gx0,gx1,gy0,gy1=430,1170,130,400
for x in range(gx0,gx1+1,37): d.line([x,gy0,x,gy1],fill=(66,64,56),width=2)
for y in range(gy0,gy1+1,34): d.line([gx0,y,gx1,y],fill=(66,64,56),width=2)
d.line([gx0,gy1,gx0,gy0,gx1,gy0,gx1,gy1],fill=W,width=14); d.line([60,gy1,1540,gy1],fill=(130,126,110),width=4)
gl=Image.new('RGB',im.size); g=ImageDraw.Draw(gl)
for i in range(11):
    x0=random.randint(250,1350);y0=random.randint(700,850);x2=random.randint(gx0+40,gx1-40);y2=random.randint(gy0+30,gy1-40);cx=(x0+x2)/2+random.choice([-1,1])*random.randint(80,260);cy=(y0+y2)/2-120
    p=[((1-t)**2*x0+2*t*(1-t)*cx+t*t*x2,(1-t)**2*y0+2*t*(1-t)*cy+t*t*y2) for t in np.linspace(0,1,50)]
    for q in(g,): q.line(p,fill=Y,width=9); q.ellipse([x2-17,y2-17,x2+17,y2+17],fill=W); q.ellipse([x0-10,y0-10,x0+10,y0+10],outline=Y,width=4)
b=gl.filter(ImageFilter.GaussianBlur(14)); im=Image.fromarray(np.clip(np.array(im).astype(int)+np.array(gl)+np.array(b),0,255).astype('uint8'))
moldura(im,'FINALIZAÇÕES').save(T+'traj.png')
def num(n,a,b,arq):
    im=Image.new('RGB',(1000,1000),(10,10,11)); d=ImageDraw.Draw(im)
    d.text((500,430),n,font=FB(760),fill=Y,anchor='mm'); d.text((500,850),a,font=FB(120),fill=W,anchor='mm')
    moldura(im,'').save(T+arq)
num('7','ROBOZÃO','','n7.png'); num('5','BOLAS DE OURO','','n5.png')
# painel de instrumentos (sem números inventados: só barras, ondas e anéis)
im=Image.new('RGB',(1600,700),(9,9,10)); d=ImageDraw.Draw(im)
for i in range(60): 
    h=60+abs(math.sin(i*.35)*math.cos(i*.11))*330; d.rectangle([70+i*14,480-h,78+i*14,480],fill=Y if i%7 else W)
for k,r in enumerate((60,100,140,180,220)): d.arc([1250-r,290-r,1250+r,290+r],k*70,k*70+230,fill=Y if k%2 else W,width=14)
moldura(im,'PROTOCOLO CR7').save(T+'hud.png')
# recorte principal: tira a sombra que veio no recorte e aperta a borda
h=Image.open(R+'/video/projetos/giro-2212-film/assets/heroi/cr7.webp').convert('RGBA'); a=np.array(h).astype(float)
al=a[...,3]/255; al=np.clip((al-.55)/.4,0,1)
al=np.array(Image.fromarray((al*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.9)))
am=np.clip((np.minimum(a[...,0],a[...,1])-a[...,2]-60)/80,0,1); a[...,1]*=1-.085*am   # amarelo da camisa mais quente, como o da marca
a[...,3]=al; h=Image.fromarray(a.clip(0,255).astype('uint8')); h=h.crop((40,80,1670,1233)); print('heroi',h.size)
h=h.resize((h.width*3//2,h.height*3//2),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)); h.save(T+'heroi.png')
b=Image.new('RGB',h.size,(200,30,200)); b.paste(h,(0,0),h); b.resize((815,576)).save('/tmp/w/heroi.jpg')
L=[f for f in sorted(os.listdir(T)) if f!='heroi.png']; S=Image.new('RGB',(1800,1000))
for i,f in enumerate(L): im=Image.open(T+f).convert('RGB'); im.thumbnail((350,320)); S.paste(im,((i%5)*360,(i//5)*330))
S.paste(Image.open('/tmp/w/heroi.jpg').resize((480,340)),(1080,660)); S.save('/tmp/w/tex.jpg')
