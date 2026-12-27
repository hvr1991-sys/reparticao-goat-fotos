"""Traço à mão: linhas com espessura viva, papel azul, letras e estrelas. Tudo em 1080x1920, a 12 desenhos/s."""
import cv2, numpy as np
W, H, SS = 1080, 1920, 2
AZUL=(120,16,10); BRANCO=(255,255,255); AMARELO=(14,150,166); LILAS=(231,131,122); CREME=(150,245,250)  # BGR, medidas na referência

def papel(seed):
    r=np.random.default_rng(seed); im=np.zeros((H,W),np.float32)
    for gx,gy,a in ((9,6,5.0),(26,14,3.0),(120,50,1.7)):
        im+=cv2.resize(r.normal(0,1,(gy,gx)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*a*.55
    b=np.zeros((H,W),np.float32)                       # borda manchada de tinta, só em alguns lados
    for _ in range(3):
        lado=r.integers(4); n=int(r.integers(5,12)); L=H if lado<2 else W
        p=np.cumsum(r.normal(0,5,n)); xs=np.linspace(r.uniform(0,L*.6),L*r.uniform(.6,1),n); d=np.abs(p-p.mean())+4
        pts=np.stack([d,xs],1) if lado==0 else np.stack([W-d,xs],1) if lado==1 else np.stack([xs,d],1) if lado==2 else np.stack([xs,H-d],1)
        cv2.polylines(b,[pts.astype(np.int32)],False,1.0,int(r.integers(10,26)))
    im-=cv2.GaussianBlur(b,(0,0),7)*17
    f=np.array(AZUL,np.float32)[None,None]+im[...,None]*np.array([1.0,.42,.34],np.float32)
    return np.clip(f,0,255)

class Folha:
    def __init__(s,seed): s.r=np.random.default_rng(seed); s.c=np.zeros((H*SS,W*SS,3),np.uint8); s.a=np.zeros((H*SS,W*SS),np.uint8)
    def linha(s,p,cor,esp=5.0,treme=.8,afina=True):
        """p: pontos (n,2). Reamostra, treme de leve e desenha com a ponta mais fina."""
        p=np.asarray(p,float)
        if len(p)<2: return
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
        if d[-1]<2: return
        n=max(4,int(d[-1]/4)); t=np.linspace(0,d[-1],n); q=np.stack([np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])],1)
        k=max(3,int(n/7)); rz=np.stack([np.interp(np.arange(n),np.linspace(0,n-1,k),s.r.normal(0,treme,k)) for _ in (0,1)],1); q=q+rz
        w=esp*(1+.13*np.interp(np.arange(n),np.linspace(0,n-1,k),s.r.normal(0,1,k)))
        if afina: u=np.linspace(0,1,n); w=w*np.clip(.62+3.2*np.minimum(u,1-u),0,1)
        Q=(q*SS*16).round().astype(int)
        for i in range(n-1):
            e=max(1,int(round((w[i]+w[i+1])/2*SS)))
            cv2.line(s.c,tuple(Q[i]),tuple(Q[i+1]),cor,e,cv2.LINE_AA,4); cv2.line(s.a,tuple(Q[i]),tuple(Q[i+1]),255,e,cv2.LINE_AA,4)
    def oval(s,c,rx,ry,cor,esp=5.0,ab=.12,ang=None):
        a0=s.r.uniform(0,6.28) if ang is None else ang; t=np.linspace(a0,a0+6.28*(1-ab*s.r.uniform(.3,1.6)),26)
        s.linha(np.stack([c[0]+rx*np.cos(t),c[1]+ry*np.sin(t)],1),cor,esp,.5)
    def cheio(s,p,cor):
        q=(np.asarray(p)*SS*16).round().astype(np.int32); cv2.fillPoly(s.c,[q],cor,cv2.LINE_AA,4); cv2.fillPoly(s.a,[q],255,cv2.LINE_AA,4)
    def apaga(s,p):
        q=(np.asarray(p)*SS*16).round().astype(np.int32); cv2.fillPoly(s.a,[q],0,cv2.LINE_8,4); cv2.fillPoly(s.c,[q],(0,0,0),cv2.LINE_8,4)
    def estrela(s,c,r,cor=BRANCO,ang=0.):
        k=np.arange(10); R=np.where(k%2==0,r,r*.40)*(1+s.r.normal(0,.018,10)); t=-np.pi/2+k*np.pi/5+ang+s.r.normal(0,.012,10)
        p=np.stack([c[0]+R*np.cos(t),c[1]+R*np.sin(t)],1); s.cheio(p,cor); s.linha(np.r_[p,p[:1]],cor,4,.6,False)
    def texto(s,tx,x,y,h,cor=CREME,esp=6.0,ate=1.):
        """Letra de mão feita de traços; (x,y) = canto esquerdo da base. ate = quanto da palavra já foi escrito."""
        L=[]
        for ch in tx:
            for i,tr in enumerate(LETRAS.get(ch,[])): L.append((x,tr))
            x+=h*(LARG.get(ch,.72)+.16)
        for px,tr in L[:max(1,int(np.ceil(len(L)*ate)))]:
            t=np.array(tr,float); u=np.linspace(0,1,len(t)); v=np.linspace(0,1,24)
            if len(t)>2 and not getattr(tr,'reto',False):
                q=np.stack([np.interp(v,u,t[:,0]),np.interp(v,u,t[:,1])],1); q=cv2.GaussianBlur(np.pad(q,((4,4),(0,0)),'edge'),(1,5),0)[4:-4]
            else: q=t
            s.linha(np.stack([px+q[:,0]*h,y-h+q[:,1]*h],1),cor,esp,1.0,False)
    def sai(s,fundo,mult=1.):
        a=cv2.resize(s.a,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255*mult
        c=cv2.resize(s.c,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32); m=np.maximum(cv2.resize(s.a,(W,H),interpolation=cv2.INTER_AREA)[...,None]/255.,1e-3)
        return np.clip(fundo*(1-a)+np.clip(c/m,0,255)*a,0,255).astype(np.uint8)

LARG={'I':.12,'L':.5,'S':.55}
LETRAS={'G':[[(.68,.18),(.5,.02),(.25,.06),(.05,.35),(.05,.68),(.25,.97),(.5,.97),(.7,.78),(.7,.55),(.42,.55)]],
 'O':[[(.38,.02),(.12,.14),(.02,.5),(.14,.86),(.4,.98),(.66,.84),(.75,.48),(.62,.12),(.38,.02),(.3,.04)]],
 'L':[[(.06,.0),(.05,.5),(.06,.97),(.3,.95),(.52,.93)]],
 'P':[[(.08,.02),(.07,.98)],[(.05,.06),(.4,.0),(.62,.2),(.5,.45),(.08,.52)]],
 'S':[[(.52,.12),(.3,.0),(.08,.14),(.12,.38),(.42,.55),(.5,.8),(.28,.99),(.02,.88)]],
 'C':[[(.66,.18),(.45,.01),(.16,.1),(.02,.45),(.1,.82),(.36,.99),(.66,.84)]],
 'R':[[(.08,.02),(.07,.98)],[(.05,.06),(.4,.0),(.6,.2),(.48,.44),(.1,.52)],[(.28,.52),(.62,.98)]],
 'I':[[(.06,.02),(.05,.98)]],
 '1':[[(.02,.2),(.2,.02)],[(.2,.02),(.2,.98)]],
 '0':[[(.3,.02),(.1,.14),(.02,.5),(.1,.86),(.3,.98),(.5,.84),(.58,.48),(.48,.12),(.3,.02),(.24,.05)]],
 '3':[[(.04,.12),(.25,.0),(.5,.12),(.46,.36),(.2,.47)],[(.2,.47),(.52,.56),(.56,.82),(.3,.99),(.02,.88)]],
 "'":[[(.1,.0),(.04,.24)]]}
LARG.update({'1':.26,'0':.6,'3':.58,"'":.12})
LETRAS.update({'U':[[(.04,.0),(.03,.5),(.1,.86),(.34,.99),(.58,.86),(.66,.5),(.66,.0)]],'7':[[(.02,.04),(.54,.02)],[(.54,.02),(.2,.98)]]}); LARG.update({'U':.68,'7':.55})
