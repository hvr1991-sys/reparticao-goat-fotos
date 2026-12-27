"""Gol desenhado: python3 filme.py <pasta-do-estudo> <saida> [desenho desenho ...]"""
import sys, os, json, pickle
from multiprocessing import Pool
from gente import *
PASTA,SAI=sys.argv[1],sys.argv[2]
MOSCA=cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../kit/artes-goat/img/mosca-goat.png'),-1)

def ik(ch,n,fora=False):
    ks=sorted(ch)
    if (n<ks[0] or n>ks[-1]) and not fora: return None
    v=np.array([ch[k] for k in ks],float)
    return np.array([np.interp(n,ks,v[:,i]) for i in range(v.shape[1])])
# ---- pontos lidos no lance (n = quadro, x,y em 720) ----
BOLA={1:{14:(712,285),24:(670,278),30:(642,278),36:(608,255),42:(565,211),48:(528,186),54:(495,175),60:(457,189),66:(425,228),68:(415,248),72:(386,288),76:(305,245),80:(240,223),84:(180,230),88:(122,256),92:(60,295),96:(62,302),130:(62,306)},
 2:{164:(560,470),170:(548,488),174:(560,470)},21:{184:(116,94),188:(240,197),192:(304,237),196:(423,243),200:(494,242),210:(560,236),220:(566,242),230:(520,273),232:(545,225),236:(650,120),239:(735,40)},
 22:{268:(720,310),270:(675,348),276:(556,392),280:(525,427),282:(532,447),288:(611,504),294:(706,535),297:(722,530)},
 3:{326:(20,95),330:(40,102),340:(280,142),344:(368,160),350:(462,187),352:(479,198),360:(514,194),368:(496,142),370:(487,130),376:(464,106),384:(449,95),392:(441,106),400:(413,157),408:(340,237),410:(322,256),416:(300,330),420:(292,400),426:(270,470),434:(262,478)}}
# trave: poste direito topo(x,y) e base(y)
P1={62:(-8,150,322),64:(0,158,320),68:(15,176,317),72:(25,176,313),76:(47,176,313),80:(79,171,312),84:(114,176,315),88:(146,176,321),92:(169,176,321),96:(187,170,320),140:(187,170,320)}
P2a={184:(142,-145,92),188:(425,27,264),192:(614,131,343),196:(790,190,400)}
P2b={264:(960,90,440),270:(446,118,468),276:(157,130,462),280:(22,138,462),282:(-27,141,461),288:(-109,138,461),294:(-116,133,454),300:(-104,114,442),306:(-98,95,433),312:(-91,72,430)}
P3={340:(-40,140,408),344:(70,131,403),352:(274,115,391),360:(377,97,400),368:(392,78,403),376:(398,58,409),384:(428,40,410),392:(482,18,416),400:(519,6,425),408:(522,-20,441),416:(555,-45,434),424:(605,-75,423),432:(677,-110,416),440:(735,-140,415)}
CRIS={1:{24:(10,387),36:(63,363),42:(95,375),48:(150,380),54:(217,378),60:(282,372),66:(330,345),72:(367,330),78:(412,352),84:(495,420),90:(555,443),98:(575,450)},
 2:{192:(15,440),196:(178,430),200:(305,435),210:(472,397),220:(547,367),230:(540,397),240:(450,435),250:(330,495),254:(280,510)},
 3:{340:(37,337),344:(164,328),350:(345,330),352:(390,328),360:(505,335),368:(523,358),376:(574,428),384:(599,458),392:(654,532),400:(680,584),406:(700,600)}}
CABECA={2:{200:(307,360),210:(475,335),220:(603,322),230:(612,363),240:(555,402),250:(426,510)},3:{344:(143,293),352:(341,295),360:(464,303),364:(478,315)}}
# ---- roteiro: cada desenho dura 2 quadros de 24 ----
R=[(1,n) for n in range(14,99,2)]+[(1,98)]*9
R+=[(2,n) for n in range(168,313,2)]
R+=[(3,n) for n in range(326,455,2)]+[(3,454)]*8
INI4=len(R); MINI=[15,14,13,12,12]; R+=[(4,j) for j in range(sum(MINI))]
FIM=14+38; INI5=len(R); R+=[(5,j) for j in range(FIM)]

def trave(F,T,e,d,cor,esp,ondas=0,trav=True):
    """e,d = (x,topo,base)"""
    f=lambda a,b:T(np.array([a,b],float))
    for a,b in (((e[0],e[2]),(e[0],e[1])),((e[0]-2,e[1]),(d[0]+2,d[1])),((d[0],d[1]),(d[0],d[2]))):
        if a[0]!=b[0] and not trav: continue
        p=f(a,b)
        if p[:,0].max()<-5 or p[:,0].min()>W+5: continue
        u=np.linspace(0,1,40)[:,None]; q=p[0]+(p[1]-p[0])*u
        if ondas: q=q+np.stack([np.sin(u[:,0]*26+F.r.uniform(0,6))*6*ondas*(abs(p[1,1]-p[0,1])>abs(p[1,0]-p[0,0])),0*u[:,0]],1)
        if F.r.random()<.25 and a[0]!=b[0]:                      # às vezes a caneta falha no travessão
            c=int(F.r.uniform(12,28)); F.linha(q[:c],cor,esp,1.1); F.linha(q[c+1:],cor,esp,1.1)
        else: F.linha(q,cor,esp,1.1)

def limpa(d):
    if d.get('limpo'): return                    # só o corpo dele: tira pedacinhos do marcador
    q,l,st,_=cv2.connectedComponentsWithStats(d['m']); z=1+np.argmax(st[1:,4]); d['m']=(l==z).astype(np.uint8); x,y,w,h=st[z][:4]; d['b']=np.array([x,y,x+w,y+h],float); d['limpo']=True

class Espelho:
    """No quadro aberto o marcador tapa o Cris bem no chute: entra a pose do replay, espelhada e no tamanho do lance."""
    def __init__(s,T,de,para,e): s.T,s.de,s.para,s.e,s.s=T,np.array(de),np.array(para),e,T.s*e
    def __call__(s,p): r=(np.asarray(p,float)-s.de)*s.e; r[...,0]*=-1; return s.T(r+s.para)

def eh_cris(tk,n,P):
    c=ik(CRIS[tk],n)
    if c is None: return None
    v=[d for d in P if d.get('cris')]
    if v and tk!=2: limpa(v[0]); return id(v[0])
    b=[d for d in P if d['t']=='B' or d['azul']>.16]
    b=[(np.hypot((d['b'][0]+d['b'][2])/2-c[0],(d['b'][1]+d['b'][3])/2-c[1]),k) for k,d in enumerate(b)] and [(np.hypot((d['b'][0]+d['b'][2])/2-c[0],(d['b'][1]+d['b'][3])/2-c[1]),id(d)) for d in b]
    if not b: return None
    m=min(b)
    if tk!=1 and m[0]<120: limpa([x for x in P if id(x)==m[1]][0])
    return m[1] if m[0]<(70 if tk==1 else 120) else None

def jogo(F,tk,n,G,k_no_trecho):
    T=Tr(1.25,180,450) if tk==1 else Tr(1.5,0,400)
    P=G.get({364:362,380:378,388:386,390:386,238:236,422:424}.get(n,n)+1,[]);   # desenhos ruins repetem o vizinho
    esp=4.7 if tk==1 else 5.6
    ond=0.
    if tk==2: ond=max(0,1-abs(n-261)/9)+max(0,.6-abs(n-184)/9)
    if tk==3: ond=max(0,.9-abs(n-334)/11)
    if tk==1 and n>=62:
        x,t,b=ik(P1,n,True); trave(F,T,(x-310,t+33,b+71),(x,t,b),LILAS,esp)
    if tk==2:
        if n<=196 and n>=184: x,t,b=ik(P2a,n); trave(F,T,(x,t,b),(x+574,t+127,b+138),LILAS,esp,ond)
        if n>=264: x,t,b=ik(P2b,n); trave(F,T,(x,t,b),(x+623,t+126,b+156),LILAS,esp,ond)
    if tk==3 and n>=342 :
        c=ik(P3,n)
        if c is not None: x,t,b=c; trave(F,T,(x-1000,t+40,b+30),(x,t,b),LILAS,esp,ond,t>-70)
    cr=eh_cris(tk,n,P)
    troca=tk==1 and 58<=n<=84
    for d in sorted(P,key=lambda d:d['b'][3]+(9999 if id(d)==cr else 0)):
        if troca and id(d)==cr: continue
        if d['b'][0]<3 and d['b'][2]-d['b'][0]<26: continue
        if d['b'][2]>716 and d['b'][2]-d['b'][0]<20: continue
        if tk==2 and d['b'][3]>712 and d['b'][3]-d['b'][1]<130: continue
        eu=id(d)==cr
        if eu:
            h=ik(CABECA.get(tk,{0:(0,0)}),n); deitado=(d['b'][2]-d['b'][0])>.8*(d['b'][3]-d['b'][1])
            if h is not None: d=dict(d,cab=h)
            elif deitado and d['cab'] is None: d=dict(d,semcab=True)
        cor=BRANCO if (d['t']=='B' or eu) else AMARELO
        figura(F,d,T,cor,esp*(1.38 if eu else 1),ond if not eu else 0,tk!=1)
    if troca:
        m=int(np.interp(n,[58,60,66,72,78,84],[206,210,220,231,240,250])//2*2); Q=G[m+1]; c=eh_cris(2,m,Q)
        for d in Q:
            if id(d)==c:
                h=ik(CABECA[2],m); d=dict(d,cab=h); b=d['b']; figura(F,d,Espelho(T,((b[0]+b[2])/2,(b[1]+b[3])/2),ik(CRIS[1],n),.54),BRANCO,esp*1.38,0,False)
    chaves=[tk] if tk!=2 else [2,21,22]
    for c in chaves:
        q=ik(BOLA[c],n)
        if q is not None:
            q=T(q[None])[0]; r=6.5 if tk==1 else (12.5 if tk==2 else 14)
            F.oval(q,r*(1.25 if ond else 1),r*.92,BRANCO,esp*.95,.05)
    # impacto do pé na bola: risquinhos
    for a,(kn,pt) in {1:(72,(386,288)),2:(230,(520,273)),3:(360,(514,194))}.items():
        if a==tk and 0<=n-kn<=4:
            q=T(np.array([pt],float))[0]; R0=(26 if tk==1 else 46)+(n-kn)*7
            for g in np.linspace(0,6.28,9)[:-1]+.3: F.linha([q+R0*np.array([np.cos(g),np.sin(g)]),q+(R0+(16 if tk==1 else 30))*np.array([np.cos(g),np.sin(g)])],CREME,esp,.4)
    if tk==1 and n>=92: F.texto('GOL',78,786,74,ate=min(1,(k_no_trecho-(92-14)/2+1)/4),esp=6.2)
    if tk==2 and n>=290: F.texto('GOL',250,870,150,ate=min(1,(n-288)/8),esp=8)
    if tk==2 and 206<=n<=228: F.texto('CRIS',800,1300,92,ate=min(1,(n-204)/9),esp=6.4)
    if tk==3 and n>=436: F.texto('OPS',770,575,96,cor=AMARELO,ate=min(1,(n-434)/8),esp=6.6)

# ---- final: cinco estrelas que formam a bicicleta ----
def pose_final(G):
    P=G[POSE+1]; d=[x for x in P if id(x)==eh_cris(2,POSE,P)][0]; return d
POSE=234
def arranjo(G):
    d=pose_final(G); k=d['k']; b=d['b']; e=min(880/(b[2]-b[0]),1000/(b[3]-b[1])); T=Tr(e,W/2-e*(b[0]+b[2])/2,960-e*(b[1]+b[3])/2)
    m=d['m']; ys,xs=np.nonzero(m); pe=np.array([xs[ys.argmin()],ys.min()+6]); e2=np.array([xs.min()+6,ys[xs.argmin()]]); cab=d['cab'] if d['cab'] is not None else np.array([xs.max()-14,ys[xs.argmax()]])
    q=k[[11,12],:2].mean(0); mao=k[[9,10],:2][np.argmax(k[[9,10],1])]
    pts=dict(esq=e2,quadril=q,mao=mao,cabeca=cab,pe=pe)
    return d,T,{a:T(np.array(v)[None])[0] for a,v in pts.items()}
ORD=['esq','cabeca','mao','quadril','pe']

def estrelas(F,j,G,S,fim=False):
    ac=0
    for i,nm in enumerate(ORD):
        q=S[nm]; t0=ac+MINI[i]-3; ac+=MINI[i]
        if j>=t0 or fim:
            u=99 if fim else j-t0; r=[26,66,52][u] if u<3 else 56
            F.estrela(q,r*(1. if nm!='pe' else 1.18),ang=[.05,-.06,.04,0,-.05][i])
def mini(F,j,G,S):
    ac=0
    for i,nm in enumerate(ORD):
        if j<ac+MINI[i]-3: break
        ac+=MINI[i]
    else: return
    l=j-ac

    if l<0: return
    tot=MINI[i]-3; q=S[nm]; n=int(np.interp(l,[0,tot*.55,tot],[206,230,244])//2*2); P=G[n+1]; c=eh_cris(2,n,P)
    lado=1 if q[0]<W*.62 and nm!='quadril' else -1; esc=.62; ctr=ik(CRIS[2],n)
    base=np.array([np.clip(q[0],150,W-150),q[1]]);
    T=Tr(esc,base[0]-esc*ctr[0],base[1]-esc*ctr[1]+ (0))
    esp=4.2
    if lado<0:
        T0=T; 
        class M:                                  # espelha a minicena quando a estrela fica à direita
            s=esc
            def __call__(s_,p): r=T0(p); r=np.array(r); r[...,0]=2*base[0]-r[...,0]; return r
        T=M()
    for d in P:
        if id(d)==c: figura(F,d,T,BRANCO,esp,0,False)
    gx=base[0]+lado*300; g=np.array([[gx-60,base[1]+30],[gx-60,base[1]-62],[gx+60,base[1]-78],[gx+60,base[1]+22]])
    for a,b in ((0,1),(1,2),(2,3)): F.linha(np.linspace(g[a],g[b],20),BRANCO,esp,.8)
    kx=gx-lado*10; F.oval((kx,base[1]-22),6,7,BRANCO,3.6); F.linha([(kx-5,base[1]-12),(kx-7,base[1]+6),(kx-12,base[1]+24)],BRANCO,3.6,.6); F.linha([(kx+6,base[1]-12),(kx+7,base[1]+6),(kx+12,base[1]+24)],BRANCO,3.6,.6)
    b0=T(np.array([ik(BOLA[21],min(n,231))]))[0]; k=tot*.55
    if l>k: u=min(1,(l-k)/(tot-k)); al=np.array([gx+lado*32,base[1]-48]); b0=b0+(al-b0)*u+[0,-46*np.sin(np.pi*u)]
    F.oval(b0,6,5,BRANCO,3.8,.05)

def final(F,j,G,S,d,T):
    # a linha liga as estrelas e vira o Cris
    if j>=5:
        ate=min(1,(j-4)/9); guarda=F.linha
        def parcial(p,cor,esp=5.,treme=.8,afina=True):
            p=np.asarray(p,float); m=max(2,int(len(p)*ate)); guarda(p[:m],cor,esp,treme,afina)
        F.linha=parcial; figura(F,d,T,BRANCO,8.5,0,False); F.linha=guarda
    u=min(1,(j+1)/11)
    liga=[S[k] for k in ('esq','quadril','pe')],[S[k] for k in ('quadril','cabeca','mao')]
    for L in liga:
        L=np.array(L); s=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]; v=np.linspace(0,s[-1]*min(1,u*1.6),60)
        F.linha(np.stack([np.interp(v,s,L[:,0]),np.interp(v,s,L[:,1])],1),LILAS,3.6,.9)
    if j>=9:
        q=T(np.array([ik(BOLA[21],POSE)]))[0]; q=S['pe']+np.array([150,-70]); F.oval(q,34,32,CREME,7,.05)

G=None
def desenha(i):
    global G
    if G is None: G=pickle.load(open(PASTA+'/gente.pkl','rb'))
    tk,n=R[i]; F=Folha(1000+i); fundo=PAP[(i*5+i//7)%len(PAP)] if PAP else papel(i)
    if tk<=3:
        ini=[k for k,(a,_) in enumerate(R) if a==tk][0]; jogo(F,tk,n,G,i-ini)
    else:
        d,T,S=arranjo(G)
        if tk==4: estrelas(F,n,G,S); mini(F,n,G,S)
        else: final(F,n,G,S,d,T); estrelas(F,n,G,S,True)
    im=F.sai(fundo)
    m=cv2.resize(MOSCA,(150,int(MOSCA.shape[0]*150/MOSCA.shape[1])),interpolation=cv2.INTER_AREA); h=m.shape[0]; a=m[...,3:]/255.; x=W-56-150
    im[150:150+h,x:x+150]=(im[150:150+h,x:x+150]*(1-a)+m[...,:3]*a).astype(np.uint8)
    cv2.imwrite(f'{SAI}/{i:04d}.png',im); return i
PAP=[]
if __name__=='__main__':
    cv2.setNumThreads(1); os.makedirs(SAI,exist_ok=True)
    if not os.path.exists(PASTA+'/gente.pkl') or os.path.getmtime(PASTA+'/gente.pkl')<os.path.getmtime(os.path.join(os.path.dirname(os.path.abspath(__file__)),'gente.py')): 
        pickle.dump(acha_cris(tapa_buracos(carrega(PASTA)),PASTA,CRIS),open(PASTA+'/gente.pkl','wb'))
    PAP=[papel(s) for s in range(9)]
    qs=[int(x) for x in sys.argv[3:]] or range(len(R))
    print(len(R),'desenhos',len(R)/12,'s; trechos em',[(a,[k for k,(b,_) in enumerate(R) if b==a][0]/12) for a in range(1,6)])
    with Pool(4) as p: list(p.imap_unordered(desenha,qs,4))
