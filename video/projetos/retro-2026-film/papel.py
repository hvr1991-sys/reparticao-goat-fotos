"""Papéis da colagem: fundos, faixas rasgadas, adesivos (contorno branco) e fitas. Uso: python3 papel.py -> assets/img/"""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage as nd
O='assets/img/'; R=np.random.default_rng(2026)
CORES=dict(creme=(241,236,220),kraft=(196,160,112),amarelo=(255,211,24),preto=(20,20,20),branco=(250,248,240))
def ruido(h,w,esc,r=R):
    a=r.standard_normal((h//esc+3,w//esc+3)); return nd.zoom(a,esc,order=1)[:h,:w]
def papel(h,w,cor,ret=False):
    """cor com grão, fibras e manchas leves; ret = retícula de pontos"""
    c=np.array(CORES[cor],float); g=ruido(h,w,2)*1.6+ruido(h,w,5)*1.5+ruido(h,w,60)*1.6+R.standard_normal((h,w))*2.2
    f=np.zeros((h,w)); 
    for _ in range(h*w//9000):
        y,x=R.integers(0,h-1),R.integers(0,w-1); L=R.integers(6,26); t=np.linspace(0,1,L*2); an=R.random()*6.3
        yy=np.clip((y+np.sin(an)*t*L+3*np.sin(3*t)).astype(int),0,h-1); xx=np.clip((x+np.cos(an)*t*L).astype(int),0,w-1); f[yy,xx]=R.choice([-9,7])
    im=c+(g+nd.gaussian_filter(f,.6)*1.5)[...,None]
    if ret:
        yy,xx=np.mgrid[:h,:w]; p=13; u,v=(xx+yy)/1.414,(xx-yy)/1.414
        d=np.hypot((u%p)-p/2,(v%p)-p/2); m=np.clip(4.1+ruido(h,w,120)*.35-d+.5,0,1)[...,None]
        k=np.array((24,24,24) if cor!='preto' else (58,54,40),float); im=im*(1-m)+k*m
    return np.clip(im,0,255)
def borda(n,amp,seed,passo=1):
    r=np.random.default_rng(seed); s=np.zeros(n); x=np.arange(n)
    for e,a in ((230,1),(70,.5),(24,.3),(9,.22),(4,.14)):
        p=r.standard_normal(n//e+3); s+=np.interp(x,np.arange(len(p))*e,p)*a
    return s*amp
def rasgado(w,h,cor,seed,lados='tb',amp=9,ret=False,m=40):
    """pedaço rasgado com a fibra branca aparecendo na borda; m = margem para sombra"""
    H,W=h+2*m,w+2*m; yy,xx=np.mgrid[:H,:W].astype(float); d=np.full((H,W),99.); di=d.copy()
    def lado(dist,n,sd):
        nonlocal d,di
        d=np.minimum(d,dist-borda(n,amp,sd)); di=np.minimum(di,dist-borda(n,amp,sd)-(7+np.abs(borda(n,6,sd+50))))
    if 't' in lados: b=yy-m; e=borda(W,amp,seed); d=np.minimum(d,b-e); di=np.minimum(di,b-e-7-np.abs(borda(W,7,seed+50)))
    if 'b' in lados: b=H-m-yy; e=borda(W,amp,seed+1); d=np.minimum(d,b-e); di=np.minimum(di,b-e-7-np.abs(borda(W,7,seed+51)))
    if 'l' in lados: b=xx-m; e=borda(H,amp,seed+2)[:,None]; d=np.minimum(d,b-e); di=np.minimum(di,b-e-7-np.abs(borda(H,7,seed+52))[:,None])
    if 'r' in lados: b=W-m-xx; e=borda(H,amp,seed+3)[:,None]; d=np.minimum(d,b-e); di=np.minimum(di,b-e-7-np.abs(borda(H,7,seed+53))[:,None])
    a=np.clip(d+.5,0,1); ai=np.clip(di+.5,0,1)[...,None]
    c=papel(H,W,cor,ret)*ai+papel(H,W,'branco')*(1-ai)
    sh=nd.gaussian_filter(nd.shift(a,(9,3),order=0,mode='nearest'),9)*.42
    A=a+sh*(1-a); rgb=c*(a/np.maximum(A,1e-4))[...,None]
    return Image.fromarray(np.dstack([np.clip(rgb,0,255),A*255]).astype('uint8'))
def fundo(nome,base,pecas,ret=False):
    im=Image.fromarray(papel(1920,1080,base,ret).astype('uint8')).convert('RGBA')
    for (w,h,cor,lados,x,y,rot,rt) in pecas:
        p=rasgado(w,h,cor,int(R.integers(1e6)),lados,ret=rt).rotate(rot,Image.BICUBIC,expand=True)
        im.alpha_composite(p,(max(x,0),max(y,0)),(max(-x,0),max(-y,0)))
    im.convert('RGB').save(O+nome+'.jpg',quality=93)
T='tblr'
fundo('f0','creme',[(640,800,'branco',T,-120,-120,0,1),(620,720,'kraft',T,520,-120,1,0),(700,760,'amarelo',T,480,640,-2,0),(430,500,'branco',T,-90,1080,2,1)])
fundo('f1','creme',[(1300,190,'branco','t',-80,1760,1,1),(520,330,'amarelo',T,-160,-110,-4,0)])
fundo('f2','amarelo',[(1300,330,'kraft','b',-80,-270,0,0),(620,760,'creme',T,560,980,3,0)])
fundo('f3','preto',[(1300,300,'amarelo','t',-80,1690,-1,0),(560,420,'preto',T,-160,-120,5,1)])
fundo('f4','kraft',[(1300,280,'preto','b',-80,-220,-1,0),(700,900,'creme',T,-140,1000,3,0),(560,620,'branco',T,640,1180,-3,1)])
fundo('f5','amarelo',[(1300,280,'creme','b',-80,-220,1,0),(1300,300,'preto','t',-80,1700,1,0)])
fundo('f6','creme',[(560,1350,'branco',T,650,300,2,1),(900,620,'kraft',T,-180,1260,-3,0)])
fundo('f7','preto',[(1300,300,'creme','b',-80,-240,1,0),(1300,250,'kraft','t',-80,1740,-1,0)])
fundo('f8','amarelo',[(1500,1200,'creme','t',-200,960,-5,0)])
fundo('f9','preto',[(1300,260,'amarelo','b',-80,-200,-1,0),(1300,230,'preto','t',-80,1750,1,1)])
fundo('f10','creme',[(1300,300,'kraft','b',-80,-240,0,0),(1300,330,'amarelo','t',-80,1680,1,0)])
fundo('f11','kraft',[(1300,240,'creme','b',-80,-180,1,0),(1300,420,'preto','t',-80,1620,-1,0)])
fundo('f12','amarelo',[(1300,260,'preto','b',-80,-200,-1,0),(1300,330,'creme','t',-80,1700,1,0)])
fundo('f13','amarelo',[(1300,470,'creme','tb',-80,430,-1,0)])
# faixas da frente (escondem a base dos adesivos)
for n,c,h,r in (('t0','preto',470,1),('t2','preto',330,0),('t4','amarelo',330,0),('t6','amarelo',330,0)): rasgado(1240,h,c,77+h+r,'tb').save(O+n+'.webp',quality=90)
def adesivo(n,alt,esp=11):
    i=Image.open(f'recortes/{n}.webp').convert('RGBA'); k=alt/i.height; i=i.resize((round(i.width*k),alt),Image.LANCZOS); m=40
    p=Image.new('RGBA',(i.width+2*m,alt+2*m)); p.paste(i,(m,m)); a=np.asarray(p,float); al=a[...,3]/255
    al=np.clip((al-.35)/.5,0,1)
    b=al>.5; l,q=nd.label(b); z=nd.sum(b,l,range(1,q+1)); al*=np.isin(l,1+np.flatnonzero(z>.02*z.max()))|~b  # sem pedaços soltos
    al=np.where(nd.binary_dilation(np.isin(l,1+np.flatnonzero(z>.02*z.max())),iterations=2),al,0)
    dist=nd.distance_transform_edt(al<.5); w=np.clip(esp+.5-nd.gaussian_filter(dist,1.5),0,1)
    sh=nd.gaussian_filter(np.roll(w,(8,5),(0,1)),8)*.45
    rgb=a[...,:3]*al[...,None]+np.array([252,250,244.])*(1-al[...,None]); W=np.maximum(w,al); A=W+sh*(1-W)
    out=np.dstack([np.clip(rgb*(W/np.maximum(A,1e-4))[...,None],0,255),A*255]).astype('uint8'); Image.fromarray(out).save(O+f'st-{n}.webp',quality=92); print(n,out.shape)
for n,h in (('cr7grito',800),('bandeira',980),('cr7salto',900),('mane',860),('cr7pe',1230)): adesivo(n,h)
for k,(w,h) in enumerate(((250,74),(210,70),(330,150))): # fita crepe; a última cobre o logo queimado do vídeo 1
    f=rasgado(w,h,'creme',900+k,'lr',amp=3,m=16); a=np.asarray(f).copy(); a[...,:3]=np.clip(a[...,:3]*np.array([.98,.94,.80]),0,255).astype('uint8'); Image.fromarray(a).save(O+f'fita{k}.webp',quality=92)
for c in ('creme','kraft','amarelo','preto','branco'): Image.fromarray(papel(420,420,c).astype('uint8')).save(O+f'p-{c}.jpg',quality=90)
Image.fromarray(papel(420,420,'branco',True).astype('uint8')).save(O+'p-reticula.jpg',quality=92)
# ajuste 3: agenda do que vem por aí
fundo('f14','preto',[(1300,280,'amarelo','b',-80,-210,1,0),(700,760,'preto',T,520,560,-3,1)])
fundo('f15','kraft',[(1300,260,'preto','b',-80,-190,-1,0),(760,1100,'creme',T,-160,760,2,0)])
fundo('f16','preto',[(620,560,'preto',T,-140,-140,4,1)])
fundo('f17','amarelo',[(1300,260,'creme','b',-80,-190,1,0),(1300,300,'preto','t',-80,1730,-1,0)])
rasgado(1240,560,'amarelo',411,'tb').save(O+'t16.webp',quality=90); rasgado(1240,330,'amarelo',415,'tb').save(O+'t14.webp',quality=90)
for n,h in (('cr7taca',760),('hilal',800)): adesivo(n,h)
