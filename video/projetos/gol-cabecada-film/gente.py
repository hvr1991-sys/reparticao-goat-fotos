"""Contorno à mão das silhuetas (o mesmo traço do primeiro gol desenhado)."""
import cv2, numpy as np
from traco import *

def figura(F,d,T,cor,esp,ondas=0.,grande=False):
    """T: função src(720)->tela. Contorno aberto nas pontas + cabeça redonda + braços por dentro."""
    s=T.s; x1,y1,x2,y2=d['b']; alt=max(y2-y1,(x2-x1)*.8)
    M=cv2.resize(d['m'][max(0,int(y1)-6):int(y2)+7,max(0,int(x1)-6):int(x2)+7].astype(np.float32),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    ox,oy=max(0,int(x1)-6),max(0,int(y1)-6); M=cv2.GaussianBlur(M,(0,0),3 if alt<140 else 4.5)
    cs,_=cv2.findContours((M>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    if not cs: return
    cs=[c for c in cs if cv2.contourArea(c)>.12*max(cv2.contourArea(q) for q in cs)]
    cab=d['cab']; rc=(.082 if alt<140 else .078)*alt
    if (x2-x1)>1.15*(y2-y1): rc=.072*alt
    if d['k'] is not None:      # corpo deitado ou no ar: altura pelo tronco
        k=d['k']
        if k[[5,6,11,12],2].min()>.3: tr=np.hypot(*(k[[5,6],:2].mean(0)-k[[11,12],:2].mean(0))); rc=np.clip(tr*.24,.6*rc,1.35*rc)
    if cab is None and not d.get('semcab') and y1>8 and y2-y1>1.2*(x2-x1):        # em pé sem rosto: topo da silhueta
        ys,xs=np.nonzero(d['m'][int(y1):int(y1+.14*alt)+1]); 
        if len(xs): cab=np.array([xs.mean(),y1+rc*1.05])
    if ondas==0:
        for c in cs: F.apaga(T(c[::3,0,:].astype(float)/3+[ox,oy]))     # quem está na frente tapa quem está atrás
    for c in cs:
        q=c[:,0,:].astype(float)/3+[ox,oy]; n=len(q)
        if n<30: continue
        sg=max(2.,n*.0085); kz=int(sg*3)*2+1
        g=np.exp(-.5*((np.arange(kz)-kz//2)/sg)**2); g/=g.sum(); e=np.concatenate([q[-kz:],q,q[:kz]])
        q=np.stack([np.convolve(e[:,a],g,'same')[kz:-kz] for a in (0,1)],1)
        # curvatura: a mão levanta a caneta nas pontas (pés, mãos, entre as pernas)
        L=max(4,int(n*.022)); v1=q-np.roll(q,L,0); v2=np.roll(q,-L,0)-q; an=np.abs(np.angle((v2[:,0]+1j*v2[:,1])*np.conj(v1[:,0]+1j*v1[:,1])))
        viva=np.ones(n,bool)
        if cab is not None: viva&=np.hypot(*(q-cab).T)>rc*1.45
        viva&=(q[:,0]>4)&(q[:,0]<715)&(q[:,1]<715)&(q[:,1]>4)
        a=an*F.r.uniform(.8,1.2)+F.r.normal(0,.05,n); usados=[]
        for i in np.argsort(-a):
            if len(usados)>=(5 if grande else 4): break
            if all(min(abs(i-u),n-abs(i-u))>n*.11 for u in usados):
                usados.append(i); g_=int(n*F.r.uniform(.010,.022)); viva[np.arange(i-g_,i+g_)%n]=False
        if viva.all(): viva[:3]=False
        ini=np.argmin(viva); v=np.roll(viva,-ini); q=np.roll(q,-ini,0); i=0
        while i<n:
            if v[i]:
                j=i
                while j<n and v[j]: j+=1
                if j-i>n*.035:
                    t=T(q[i:j:2])
                    if ondas>0: t=t+np.stack([np.sin(t[:,1]/(9+4*ondas)*2+F.r.uniform(0,6))*ondas*7,0*t[:,1]],1)
                    F.linha(t,cor,esp,.7 if not grande else 1.0)
                i=j
            else: i+=1
    if cab is not None and 4<cab[0]<716 and 4<cab[1]<716:
        F.oval(T(cab[None])[0],rc*s*.92,rc*s*1.12,cor,esp)
    if grande and d['k'] is not None and ondas==0:
        k=d['k']; M0=cv2.dilate(d['m'],np.ones((3,3),np.uint8))
        den=lambda p:0<=int(p[0])<720 and 0<=int(p[1])<720 and M0[int(p[1]),int(p[0])]>0
        for h_,j_ in ((11,13),(12,14)):         # barra do calção
            if k[[h_,j_],2].min()>.5:
                a,b=k[h_,:2],k[j_,:2]; c0=a+(b-a)*.62; nrm=np.array([-(b-a)[1],(b-a)[0]])/(np.hypot(*(b-a))+1e-6)
                p=[c0+nrm*u for u in np.linspace(-.10*alt,.10*alt,25)]; p=[x for x in p if den(x)]
                if len(p)>6: F.linha(T(np.array(p[2:-2])),cor,esp*.8,.6)
        for a_,b_,c_ in ((5,7,9),(6,8,10)):     # braço por dentro do corpo
            if k[[a_,b_,c_],2].min()>.6:
                p=np.array([k[a_,:2]+(k[b_,:2]-k[a_,:2])*.35,k[b_,:2],k[c_,:2]])
                t=np.array([den(x) for x in p]); mid=(k[b_,:2]); 
                e=cv2.erode(d['m'],np.ones((int(alt*.05)|1,)*2,np.uint8))
                if t.all() and e[int(np.clip(mid[1],0,719)),int(np.clip(mid[0],0,719))]: F.linha(T(p),cor,esp*.8,.8)

class Tr:
    def __init__(s,esc,dx,dy): s.s,s.dx,s.dy=esc,dx,dy
    def __call__(s,p): return np.asarray(p,float)*s.s+[s.dx,s.dy]
