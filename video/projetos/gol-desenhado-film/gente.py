"""Do lance estudado para o traço: transforma as silhuetas (seg3) em desenho de contorno, como na referência."""
import cv2, numpy as np, pickle, glob
from traco import *

def carrega(pasta):
    D={}
    for f in glob.glob(f'{pasta}/s_[ab][0-9].pkl'): D.update(pickle.load(open(f,'rb')))
    P={}
    for i,(o,ps) in sorted(D.items()):
        im=cv2.imread(f'{pasta}/f/{i:04d}.png'); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); out=[]
        for c,p,b,m,k,w in o:
            if c!=0 or p<.25: continue
            bx,by,x2,y2=b; h=y2-by; larg=x2-bx
            if max(h,larg)<40 or max(h,larg)>735: continue
            # recorte cortado na emenda entre as duas metades do quadro aberto: fica o inteiro da outra metade
            if i<120 and ((w[0]>0 and bx<w[0]+3) or (w[2]<719 and x2>w[2]-3)): continue
            mm=cv2.resize(m.astype(np.uint8),(max(1,int(round(larg))),max(1,int(round(h)))),interpolation=cv2.INTER_AREA)
            M=np.zeros((720,720),np.uint8); X,Y=int(round(bx)),int(round(by)); X=max(X,0);Y=max(Y,0)
            mm=mm[:720-Y,:720-X]; M[Y:Y+mm.shape[0],X:X+mm.shape[1]]=mm
            if M.sum()<150: continue
            px=hsv[M>0]; H_,S_,V_=px[:,0].astype(int),px[:,1],px[:,2]
            azul=np.mean((H_>92)&(H_<118)&(S_>105)&(V_>64)); am=np.mean((H_>20)&(H_<44)&(S_>125)&(V_>165))
            # pé na grama? (torcida, seguranças e fotógrafos ficam fora do desenho)
            fy=min(719,int(y2)); fx0,fx1=max(0,int(bx)),min(720,int(x2)); fa=hsv[max(0,fy-6):min(720,fy+10),fx0:fx1]
            gr=np.mean((fa[...,0]>34)&(fa[...,0]<62)&(fa[...,1]>90)) if fa.size else 0
            if gr<.22 and y2<712: continue
            if am>.16: continue
            cab=None; bestk=None; best=0
            for pb,q in ps:
                ix=max(0,min(x2,pb[2])-max(bx,pb[0]))*max(0,min(y2,pb[3])-max(by,pb[1])); u=(x2-bx)*(y2-by)+(pb[2]-pb[0])*(pb[3]-pb[1])-ix
                if ix/u>best: best=ix/u; bestk=q
            if best>.45:
                g=bestk[:5]; g=g[g[:,2]>.35]
                if len(g): cab=g[:,:2].mean(0)
                elif bestk[5:7,2].min()>.4: cab=None
            if 340<i<405 and azul>.12:                 # o segurança de colete atrás dele sai da silhueta
                hv=((hsv[...,0]>22)&(hsv[...,0]<46)&(hsv[...,1]>110)&(hsv[...,2]>150)).astype(np.uint8); hv=cv2.dilate(hv,np.ones((5,5),np.uint8)); hv[330:]=0
                M=cv2.morphologyEx(M*(1-hv),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
                if M.sum()<150: continue
                ys,xs=np.nonzero(M); bx,x2,by,y2=xs.min(),xs.max()+1,ys.min(),ys.max()+1
            if i<120 and (y2>640 or am>.07): continue
            if 326<i<470 and y2<330: continue
            out.append(dict(p=p,b=np.array([bx,by,x2,y2]),m=M,t='B' if azul>.28 else 'J',azul=azul,cab=cab,k=bestk if best>.45 else None))
        out.sort(key=lambda d:-d['p']); fica=[]
        for d in out:
            ok=True
            for e in fica:
                it=np.logical_and(d['m'],e['m']).sum()
                if it>.55*min(d['m'].sum(),e['m'].sum()): ok=False;break
            if ok: fica.append(d)
        P[i]=fica
    return P

def acha_cris(P,pasta,CRIS):
    """Quando o marcador tapa o Cris, a silhueta dele sai da cor da camisa em volta do ponto anotado."""
    for tk,faixa,raio in ((1,range(24,99,2),50),(3,range(366,403,2),105)):
        for n in faixa:
            if n+1 not in P: continue
            ks=sorted(CRIS[tk]); c=np.array([np.interp(n,ks,[CRIS[tk][k][a] for k in ks]) for a in (0,1)])
            perto=[d for d in P[n+1] if d['azul']>.16 and np.hypot((d['b'][0]+d['b'][2])/2-c[0],(d['b'][1]+d['b'][3])/2-c[1])<raio*.8]
            if tk==1: perto=[d for d in perto if not (n>=50 and n<=80 and (d['b'][1]+d['b'][3])/2>c[1]+22)]
            if perto: min(perto,key=lambda d:np.hypot((d['b'][0]+d['b'][2])/2-c[0],(d['b'][1]+d['b'][3])/2-c[1]))['cris']=True; continue
            h=cv2.cvtColor(cv2.imread(f'{pasta}/f/{n+1:04d}.png'),cv2.COLOR_BGR2HSV); m=((h[...,0]>90)&(h[...,0]<122)&(h[...,1]>85)).astype(np.uint8)
            yy,xx=np.mgrid[:720,:720]; m[np.hypot(xx-c[0],(yy-c[1]))>raio]=0
            if tk==3: m[:330]=0
            for d in P[n+1]:
                if d['t']=='B': m[cv2.dilate(d['m'],np.ones((5,5),np.uint8))>0]=0
            k=5 if tk==1 else 9; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((k,k),np.uint8)); q,l,st,_=cv2.connectedComponentsWithStats(m)
            if q<2: continue
            z=1+np.argmax(st[1:,4]); x,y,w,hh,ar=st[z]
            if ar<(120 if tk==1 else 500): continue
            m=(l==z).astype(np.uint8); P[n+1].append(dict(p=.5,b=np.array([x,y,x+w,y+hh],float),m=m,t='B',azul=1.,cab=None,k=None,semcab=True,cris=True))
    return P

def iou(a,b):
    ix=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return ix/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-ix+1e-6)

def tapa_buracos(P):
    """Jogador que some por 1 ou 2 desenhos volta, levado do vizinho (sem piscar)."""
    ks=sorted(P)
    for salto in (2,3):
        for j in range(len(ks)-salto):
            a,z=ks[j],ks[j+salto]
            if z-a!=2*salto: continue
            for d in list(P[a]):
                m=[e for e in P[z] if e['t']==d['t'] and iou(d['b'],e['b'])>.5]
                if not m: continue
                e=max(m,key=lambda e:iou(d['b'],e['b']))
                for s in range(1,salto):
                    q=P[ks[j+s]]; bb=d['b']+(e['b']-d['b'])*s/salto
                    if any(iou(bb,x['b'])>.3 for x in q): continue
                    sh=(bb-d['b']); M=cv2.warpAffine(d['m'],np.float32([[1,0,sh[0]],[0,1,sh[1]]]),(720,720))
                    q.append(dict(d,b=bb,m=M,cab=None if d['cab'] is None else d['cab']+sh[:2],k=None if d['k'] is None else d['k']+np.r_[sh[:2],0],falso=True))
    return P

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
