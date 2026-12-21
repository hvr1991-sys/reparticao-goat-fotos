#!/usr/bin/env python3
"""Vinheta do troféu: câmera 2.5D (foto ampliada + mapa de profundidade) com luz que corre, foco curto e borrão de movimento.
uso: render.py quadros DIR [ini fim passo] | render.py folha saida.jpg t1 t2 ...
Coordenadas em pixels da foto original (1672x941)."""
import sys,os,cv2,numpy as np
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets')
FPS=30;DUR=11.0;W,H=1920,1080;X0,Y0,CW,CH=540,170,600,630
cv2.setNumThreads(1)
lin=lambda a:(a.astype(np.float32)/255)**2.2
def carregar():
    full=cv2.imread(f'{A}/trofeu.png'); K=4
    base=cv2.resize(full,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)
    c4=cv2.imread(f'{A}/trofeu-4x.jpg')
    m=np.zeros(c4.shape[:2],np.float32);m[60:-60,60:-60]=1;m=cv2.blur(m,(101,101))[...,None]
    r=base[Y0*K:(Y0+CH)*K,X0*K:(X0+CW)*K]; r[:]=(r*(1-m)+c4*m).astype(np.uint8)
    p=[base]
    while len(p)<4:p.append(cv2.pyrDown(p[-1]))
    f=f'{A}/trofeu-8x.jpg'; big=cv2.imread(f) if os.path.exists(f) else None
    # profundidade: fora do troféu repete a borda (silhueta anda rígida)
    d=np.load(f'{A}/prof.npy').astype(np.float32)
    lum=cv2.resize(c4,(d.shape[1],d.shape[0]),interpolation=cv2.INTER_AREA).max(2)
    ok=np.zeros(d.shape,np.uint8)
    esc=np.array([[100,170],[140,70],[270,38],[370,24],[450,64],[600,100],[590,250],[500,480],[378,553],[655,560],[655,690],[115,692],[48,660],[48,540],[290,540],[180,380],[150,295],[105,230]])
    cv2.fillPoly(ok,[esc],1)
    ok[(d<.12)]=0; ok=cv2.erode(ok,np.ones((5,5)))
    _,lab=cv2.distanceTransformWithLabels(1-ok,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    ys,xs=np.where(ok>0);lut=np.zeros(lab.max()+1,np.float32);lut[lab[ys,xs]]=d[ys,xs];d=np.where(ok>0,d,lut[lab])
    fino=cv2.GaussianBlur(d,(0,0),5)*1.6; d=cv2.GaussianBlur(d,(0,0),1.6)
    D=cv2.copyMakeBorder(d,200,200,640,640,cv2.BORDER_REPLICATE)
    gx=cv2.Sobel(fino,cv2.CV_32F,1,0);gy=cv2.Sobel(fino,cv2.CV_32F,0,1)
    N=cv2.copyMakeBorder(np.dstack([gx,gy]),200,200,640,640,cv2.BORDER_CONSTANT)
    return p,big,D,N
T=None
s01=lambda t:np.clip(t,0,1)
def suave(t):t=s01(t);return t*t*t*(t*(6*t-15)+10)
def rampa(t,k=.62):
    """rápido-lento-rápido: velocidade alta nas pontas (emenda com impulso), lenta no meio"""
    t=s01(t);return (1-k)*t+k*(4*(t-.5)**3+.5)
L=lambda a,b,u:a+(b-a)*u
# (ini,fim, centro a->b, largura a->b, giro a->b, paralaxe(x,y) a->b, foco a->b, abertura, luz(ang, pos a->b))
CENAS=[
 (0.00,0.95,(706,300),(800,246),(176,150),(-7,3),(-.10,.03,.10,-.03),(.66,.56),95,(-35,-.75,.75)),   # chifre
 (0.95,1.70,(640,300),(668,440),(150,170),(5,-2),(.03,-.10,-.03,.10),(.58,.70),95,(80,-.8,.8)),       # espessura do escudo
 (1.70,2.40,(985,238),(1026,330),(190,165),(-4,4),(.10,.02,-.10,-.04),(.28,.42),110,(60,-.8,.8)),     # canto do escudo
 (2.40,3.20,(955,420),(938,560),(165,150),(4,-4),(-.09,-.06,.09,.06),(.50,.40),110,(70,-.8,.7)),      # focinho e barba
 (3.20,3.95,(620,640),(850,628),(190,205),(-3,2),(-.10,.04,.10,0),(.72,.48),80,(10,-.8,.8)),          # mármore e ponta
 (3.95,4.90,(872,392),(898,374),(215,118),(5,-1),(.11,.05,-.09,-.02),(.62,.49),105,(-20,-.8,.65)),    # olho
]
FIM=(4.90,8.0)
def cam(t):
    f=lambda x:tuple(map(f,x)) if isinstance(x,tuple) else float(x)
    return {k:f(x) for k,x in _cam(t).items()}
def _cam(t):
    for c in CENAS:
        if c[0]<=t<c[1]:
            v=(t-c[0])/(c[1]-c[0]);u=rampa(v);pr=c[6]
            return dict(c=(L(c[2][0],c[3][0],u),L(c[2][1],c[3][1],u)),w=L(*c[4],u),g=L(*c[5],u),p=(L(pr[0],pr[2],u),L(pr[1],pr[3],u)),
                        f=L(*c[7],suave(v)),ab=c[8],luz=(c[9][0],L(c[9][1],c[9][2],v)),amb=.30,forca=1.25,macro=1.)
    a=FIM[0];z=suave((t-5.65)/1.55);z=.85*z+.15*s01((t-5.5)/2.5)**.8
    d=s01((t-a)/.95)
    cx=L(790,868,1-(1-d)**2);cy=709
    w=np.exp(L(np.log(L(205,250,d)),np.log(1230),z))
    k=(w-250)/(1230-250);k=s01(k)
    return dict(c=(L(cx,838,k),L(cy,474,k)),w=w,g=L(L(-3,0,d),0,z),p=(L(L(-.08,.05,d),0,z),L(.04,0,z)),f=.66,ab=L(70,0,s01(z*1.6)),
                luz=(-25,(L(-.8,.8,d/1.) if t<5.85 else L(-1.0,1.25,(t-6.3)/1.35))),amb=L(.34,1,suave((t-5.6)/1.1)),forca=L(1.3,.75,z),macro=1-z)
def disco(r):
    n=int(np.ceil(r))*2+1;y,x=np.mgrid[:n,:n]-(n//2);k=np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32);return k/k.sum()
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
SX=(xx-W/2)/W;SY=(yy-H/2)/W
def mapa(c):
    a=np.deg2rad(c['g']);co,si=float(np.cos(a)),float(np.sin(a));w=c['w']
    u=c['c'][0]+w*(SX*co-SY*si);v=c['c'][1]+w*(SX*si+SY*co)
    uh=cv2.resize(u,(W//2,H//2));vh=cv2.resize(v,(W//2,H//2));uu,vv=uh,vh
    _,_,D,N=T;e=D.shape[1]-1280;e=e/CW
    am=min(w,420)
    for _ in range(4):
        z=cv2.remap(D,(uu-X0)*e+640,(vv-Y0)*e+200,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        uu=uh+c['p'][0]*am*(z-c['f'])*1.6;vv=vh+c['p'][1]*am*(z-c['f'])*1.6
    n=cv2.remap(N,(uu-X0)*e+640,(vv-Y0)*e+200,cv2.INTER_LINEAR)
    g=lambda q:cv2.resize(q,(W,H),interpolation=cv2.INTER_LINEAR)
    return g(uu),g(vv),g(z),g(n)
def amostra(u,v,w):
    p,big,_,_=T;r=w/W  # px da foto por px de saída
    if big is not None and w<300:
        return cv2.remap(big,(u-X0)*8+3.5,(v-Y0)*8+3.5,cv2.INTER_CUBIC if r*8<.7 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    l=np.clip(np.log2(max(r*4,1e-3)),0,len(p)-1.001);i=int(l);f=l-i
    g=lambda j:cv2.remap(p[j],(u+.5)*4/2**j-.5,(v+.5)*4/2**j-.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    a=g(i);return a if f<.02 else a*(1-f)+g(i+1)*f
def quadro(i):
    t=i/FPS;c0=cam(t)
    # borrão de movimento: obturador 180°, sem atravessar o corte
    lim=max([x[1] for x in CENAS if x[1]<=t+1e-6]+[0]);prox=min([x[1] for x in CENAS if x[1]>t+1e-6]+[DUR])
    c1=cam(min(t+.5/FPS,prox-1e-4))
    des=(np.hypot(c1['c'][0]-c0['c'][0],c1['c'][1]-c0['c'][1])/c0['w']+abs(np.log(c1['w']/c0['w']))*.5)*W
    n=int(np.clip(np.ceil(des/3),1,26));img=0
    for k in range(n):
        c=cam(min(t+.5/FPS*k/n,prox-1e-4));u,v,z,nn=mapa(c);s=amostra(u,v,c['w'])
        img=img+lin(s)
        if k==n//2:ref=(u,v,z,nn,c)
    img/=n;u,v,z,nn,c=ref
    # luz que corre pela peça, entortada pelo relevo
    Lm=cv2.GaussianBlur(img,(0,0),1.2).max(2);a=float(np.deg2rad(c['luz'][0]));w=max(c['w'],1)
    esc=min(w,560)
    pos=((u-c['c'][0])*float(np.cos(a))+(v-c['c'][1])*float(np.sin(a)))/esc*1.5+(nn[...,0]*float(np.cos(a))+nn[...,1]*float(np.sin(a)))*2.2
    q=pos-c['luz'][1];faixa=np.exp(-(q/.30)**2);fio=np.exp(-(q/.10)**2)
    ouro=np.array([.36,.84,1.],np.float32)
    ganho=c['amb']+c['forca']*faixa*.75
    img=img*ganho[...,None]+(fio*c['forca']*Lm**1.6*.9)[...,None]*ouro
    img=img*(.62+.38*np.clip(Lm*3,0,1))[...,None]
    # foco curto
    if c['ab']>1:
        r=np.abs(z-c['f'])*c['ab']+np.clip(np.hypot(SX*1.0,SY*1.3)-.27,0,1)*26*c['macro']
        r=cv2.GaussianBlur(np.clip(r-2.6,0,24),(0,0),5);niv=[0,3,7,13,24]
        ps=[img]+[cv2.resize(cv2.filter2D(cv2.resize(img,(W//2,H//2),interpolation=cv2.INTER_AREA),-1,disco(x/2),borderType=cv2.BORDER_REFLECT),(W,H)) for x in niv[1:]]
        o=np.zeros_like(img)
        for j,x in enumerate(niv):
            lo=niv[j-1] if j else -1;hi=niv[j+1] if j<4 else 99
            p=np.where(r<x,(r-lo)/(x-lo),(hi-r)/(hi-x)) if j else (hi-r)/(hi-x)
            o+=ps[j]*np.clip(p,0,1)[...,None]
        img=o
    # brilho das altas luzes (só em volta do metal) e curva
    m=img.max(2,keepdims=True)+1e-6;b=cv2.resize(img*np.clip(m-.8,0,2)/m,(W//4,H//4),interpolation=cv2.INTER_AREA)
    b=cv2.GaussianBlur(b,(0,0),5)*.24+cv2.GaussianBlur(b,(0,0),16)*.05;img=img+cv2.resize(b,(W,H))
    img*=(1-.6*c['macro']*np.clip(np.hypot(SX,SY*1.2)-.30,0,1)/.3)[...,None]
    # curva que preserva a cor: comprime o canal mais alto e só clareia para o branco no pico
    m=img.max(2,keepdims=True)+1e-6;mc=np.where(m>.6,.6+.4*np.tanh((m-.6)/.75),m)
    img=img*(mc/m);br=np.clip((m-1.1)/2.6,0,.55);img=img*(1-br)+mc*br*np.array([.55,.94,1.],np.float32)
    s=np.clip(img,0,1)**(1/2.2);rng=np.random.default_rng(i)
    gr=rng.normal(0,1,(H,W)).astype(np.float32);s=s+(gr*(.004+.010*s.mean(2)))[...,None]
    return (np.clip(s,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    T=carregar()
    if sys.argv[1]=='folha':
        q=[cv2.resize(quadro(round(float(t)*FPS)),(960,540),interpolation=cv2.INTER_AREA) for t in sys.argv[3:]]
        while len(q)%2:q.append(q[-1]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(q[k:k+2]) for k in range(0,len(q),2)]),[1,88])
    else:
        d=sys.argv[2];i0,i1,ps=(list(map(int,sys.argv[3:6]))+[0,int(DUR*FPS),1][len(sys.argv)-3:]) if len(sys.argv)>3 else (0,int(DUR*FPS),1)
        for i in range(i0,i1,ps):cv2.imwrite(f'{d}/{i:04d}.png',quadro(i),[16,1])
