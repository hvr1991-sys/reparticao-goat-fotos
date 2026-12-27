"""Cabeçada de Cristiano Ronaldo na final da Copa do Rei de 2011, desenhada: python3 filme.py <pasta-de-saida> [desenho ...]
Os instantes da cabeçada e da comemoração saem de fotos reais (poses.pkl.xz); o resto do movimento é animado à mão no boneco.py."""
import sys, os, pickle, lzma
from multiprocessing import Pool
from gente import *
from boneco import *
AQ=os.path.dirname(os.path.abspath(__file__)); SAI=sys.argv[1] if len(sys.argv)>1 else 'q'
MOSCA=cv2.imread(AQ+'/../../../kit/artes-goat/img/mosca-goat.png',-1); FOTO=pickle.load(lzma.open(AQ+'/poses.pkl.xz'))
# ---- roteiro (12 desenhos por segundo) ----
N1,N2,N3,N4=80,66,30,42; SIU=66; FIM=52
R=[(1,j) for j in range(N1)]+[(2,j) for j in range(N2)]+[(3,j) for j in range(N3)]+[(4,j) for j in range(N4)]
INI5=len(R); R+=[(5,j) for j in range(SIU)]; INI6=len(R); R+=[(6,j) for j in range(FIM)]
# instantes com som: passe, devolução, cruzamento, cabeçada e bola na rede
S1=dict(passe=5,devolve=12,recebe=20,cruza=37,cabeca=53,gol=59); S2=dict(salto=18,cabeca=33,gol=43); S3=dict(cabeca=14); S5=dict(salto=20,pouso=33,estrelas=52,voa=57)
def at(j,*kv,suave=False):
    k=[a for a,_ in kv]; v=np.array([np.atleast_1d(b) for _,b in kv],float); r=np.array([np.interp(j,k,v[:,i]) for i in range(v.shape[1])])
    return r if len(r)>1 else float(r[0])
def sv(u): u=np.clip(u,0,1); return u*u*(3-2*u)
def risca(F,q,r0,r1,esp,n=8):
    for g in np.linspace(0,6.28,n+1)[:-1]+.3: F.linha([q+r0*np.array([np.cos(g),np.sin(g)]),q+r1*np.array([np.cos(g),np.sin(g)])],CREME,esp,.4)
def reta(F,a,b,cor,esp,ond=0.,n=40):
    u=np.linspace(0,1,n)[:,None]; a,b=np.array(a,float),np.array(b,float); q=a+(b-a)*u
    if ond: v=b-a; nm=np.array([-v[1],v[0]])/(np.hypot(*v)+1e-6); q=q+nm*(np.sin(u*26+F.r.uniform(0,6))*6*ond)
    F.linha(q,cor,esp,1.1)
def poe(F,ds,T,esp,ond=0.,grande=False,eu=None):
    for d in ds:
        if d is not None: figura(F,d,T,d['cor'],esp*(1.38 if d is eu else 1),0 if d is eu else ond,grande)
SALTO=dict(sobe=((12,55,4),(-22,70,6)),ar=((-8,38,5),(-30,62,8)))
# ---- poses do Cris no salto, para juntar com a foto ----
def cris_salto(u,yaw=-125):
    """u: 0 agacha, .25 impulso, .55 no alto armando, 1 cai"""
    a=lambda *v:at(u,*v)
    pe=((a((0,38),(.25,-12),(.5,-18),(.8,10),(1,22)),a((0,75),(.25,14),(.5,70),(.8,30),(1,48)),6),(a((0,20),(.25,48),(.5,-14),(.8,-4),(1,10)),a((0,70),(.25,80),(.5,40),(.8,24),(1,42)),7))
    br=((a((0,-50),(.25,70),(.5,30),(1,20)),a((0,25),(.25,70),(.5,55),(1,40)),a((0,20),(.5,42),(1,30))),(a((0,-55),(.25,60),(.5,10),(1,15)),a((0,25),(.25,60),(.5,45),(1,40)),a((0,20),(.5,48),(1,30))))
    return corpo(yaw,a((0,26),(.25,4),(.5,-12),(.7,16),(1,18)),0,pe,br)

# ================= CENA 1: a jogada inteira, de longe =================
G1=36.
def cena1(F,j):
    T=Tr(1.5,0,430); esp=5.0; s=S1
    cx=at(j,(0,-17.4),(20,-18.2),(34,-16.2)); cx=cx+(0.6-cx)*sv((j-36)/15)
    vel=0.6-(-16.5) if 38<=j<=49 else 0; ond=max(0,1-abs(j-43.5)/7)*.9
    vy=-110*(1-sv((j-36)/15))
    P=lambda X,D,h=0.:np.array([360+(X-cx)*G1,300+vy+D*13-(X-0)*1.6-h*G1])
    if j>36:                                             # gol: 7,32 x 2,44 m
        a,b=P(-3.66,0),P(3.66,0); a1,b1=P(-3.66,0,2.44),P(3.66,0,2.44)
        for u,v in ((a,a1),(a1,b1),(b1,b)):
            q=T(np.array([u,v]))
            if q[:,0].min()<1085 and q[:,0].max()>-5: reta(F,q[0],q[1],LILAS,4.6,ond if u[0]==v[0] or abs(u[0]-v[0])<30 else ond*.4)
    E=[]                                                 # (profundidade, juntas em metros, X, D, altura, cor, ele?)
    def bota(X,D,J,cor,h=0.,ele=False): E.append((D,X,h,J,cor,ele))
    f=j/7.6
    # Marcelo e Di Maria: tabela pela esquerda
    X,D=at(j,(0,(-20.3,20)),(6,(-20.0,18.6)),(13,(-19.2,16.4)),(24,(-18.6,14.5)),(45,(-17.5,13)))
    J=corpo(-40,12,0,((55,25,4),(-14,20,4)),((-35,40,20),(35,50,20))) if j in (5,6,12,13) else corre(f,-55,.8 if j<26 else .35); bota(X,D,J,BRANCO)
    X,D=at(j,(0,(-15.4,15.2)),(8,(-15.6,14.4)),(13,(-16.8,12.6)),(20,(-18.4,9.6)),(28,(-18.2,7.3)),(36,(-17.0,5.8)),(60,(-16.4,5.4)))
    if j in (7,8): J=corpo(150,6,0,((40,20,4),(-6,14,4)),((-25,40,20),(25,40,20)))
    elif 35<=j<=40: v=(j-35)/5; J=corpo(-20,at(v,(0,14),(1,-6)),0,((at(v,(0,-48),(.45,20),(1,72)),at(v,(0,85),(.45,18),(1,16)),8),(8,18,4)),((at(v,(0,60),(1,-30)),35,40),(at(v,(0,-40),(1,40)),35,40)))
    else: J=corre(f+.3,-75 if j<20 else -60 if j<35 else -20,1. if j<36 else .25)
    bota(X,D,J,BRANCO)
    # Alves (lateral) corre atrás; é batido
    X,D=at(j,(0,(-14.4,11.6)),(10,(-15.4,10.6)),(20,(-16.9,8.4)),(28,(-16.8,6.2)),(36,(-15.6,4.6)),(60,(-15,4.4)))
    J=corpo(200,0,0,((74,8,14),(-52,30,14)),((60,30,40),(-30,30,40))) if 36<=j<=42 else corre(f+.6,170 if j<16 else -70,.9); bota(X,D,J,AMARELO)
    X,D=at(j,(0,(-13.2,17.5)),(20,(-14.6,14)),(40,(-13.5,11)),(60,(-13,10))); bota(X,D,corre(f+.15,-120,.7),AMARELO)
    if j>34:
        g=np.clip((j-s['cabeca'])/6,0,1)
        X=at(j,(34,-2.2),(47,-1.0),(53,-.6),(59,-1.9),(62,-2.1)); u=np.clip((j-54)/5,0,1)
        if j<54: J=corre(j/9,0,.5) if j<48 else corpo(60,14,0,((24,40,16),(18,38,16)),((30,45,40),(30,45,40)))
        else: J=corpo(70,8,-62*sv(u),((14,30,14),(-20,44,14)),((60,10,at(u,(0,60),(1,150))),(60,10,at(u,(0,60),(1,150)))))
        bota(X,.9,J,AMARELO,at(j,(54,0),(56,.6),(59,.7),(62,0),(64,-.62)))
        # zaga e companheiros
        X,D=at(j,(34,(-.6,9.5)),(50,(.1,6.6)),(80,(.4,5.8))); bota(X,D,corre(j/8,-80,.8) if j<52 else corpo(-60,4,0,((10,12,4),(-8,10,4))),AMARELO)
        X,D=at(j,(34,(-3.4,13)),(50,(-2.3,8.3)),(80,(-2.,6.4))); bota(X,D,corre(j/8+.4,-70,.9) if j<56 else corpo(-80,2,0,((6,8,4),(-6,8,4)),((150,20,20),(150,20,20)) if j>62 else ((0,20,8),(0,20,8))),BRANCO)
        X,D=at(j,(34,(4.8,16)),(80,(3.6,12.6))); bota(X,D,corre(j/9+.2,-110,.6),AMARELO)
        X,D=at(j,(34,(-6.2,15.5)),(80,(-5.2,12))); bota(X,D,corre(j/9+.7,-60,.6),BRANCO)
        h=at(j,(47,0),(49,.45),(51,.72),(53,.78),(55,.66),(57,.36),(59,0)); X,D=at(j,(34,(.9,7.6)),(47,(1.5,4.9)),(80,(1.5,4.4)))
        J=corre(j/8,-140,.7) if j<47 else corpo(150,-4,0,((-6,24,6),(-16,40,6)),((60,20,50),(40,30,50))) if j<59 else corpo(-100,14,0,((10,14,5),(-6,10,5)),((10,20,14),(10,20,14)))
        bota(X,D,J,AMARELO,h*.6)
        h=at(j,(46,0),(48,.55),(50,1.0),(52,1.18),(54,1.12),(56,.75),(58,.3),(59,0)); X,D=at(j,(34,(7.4,14.4)),(46,(2.9,6.0)),(53,(2.35,5.2)),(60,(2.2,5.0)),(80,(5.4,6.4)))
        J=corre(j/6.4,-125,1.1) if j<45 else cris_salto(np.clip((j-45)/14,0,1)) if j<60 else corre(j/7,-20 if j<63 else 15,1.,lean=6)
        if j>=66: J=corre(j/7,15,1.,lean=4); 
        bota(X,D,J,BRANCO,h,True)
    ds=[]
    for D,X,h,J,cor,ele in sorted(E,key=lambda e:(e[5],e[0])):
        q=P(X,D,h)
        if -40<q[0]<760: ds.append((silhueta(J*G1+q,G1,cor),ele))
    eu=[d for d,e in ds if e]; poe(F,[d for d,_ in ds],T,esp,ond,False,eu[0] if eu else None)
    # bola
    DM=lambda t:at(t,(13,(-16.8,12.6)),(20,(-18.4,9.6)),(28,(-18.2,7.3)),(36,(-17.0,5.8)))
    if j<=5: X,D=at(j,(0,(-20.0,19.6)),(5,(-19.6,18.4))); h=.12
    elif j<=8: X,D=at(j,(5,(-19.6,18.4)),(8,(-15.9,14.1))); h=.12
    elif j<=12: X,D=at(j,(8,(-15.9,14.1)),(12,(-18.9,16.2))); h=.12
    elif j<=20: X,D=at(j,(12,(-18.9,16.2)),(20,(-18.7,9.0))); h=.12+.5*np.sin(np.pi*(j-12)/8)
    elif j<=37: X,D=DM(j)+[-.25,-.55-.45*abs(np.sin(j*.9))]; h=.12
    elif j<=53: u=(j-37)/16; X,D=np.array([-17.0,5.2])*(1-u)+np.array([2.05,5.1])*u; h=.12+2.78*u+2.6*4*u*(1-u)
    elif j<=59: u=(j-53)/6; X,D=np.array([2.05,5.1])*(1-u)+np.array([-3.2,0])*u; h=2.9+(2.05-2.9)*u+.25*np.sin(np.pi*u)
    else: X,D=-3.15,-.4; h=max(.12,2.05-.13*(j-59)**2*.6)
    q=T(P(X,D,h)[None])[0]; F.oval(q,6.8,6.2,BRANCO,4.8,.05)
    for a in ('cruza','cabeca'):
        if 0<=j-s[a]<=3: risca(F,q if j==s[a] else T(P(*((-17.0,5.2,.12) if a=='cruza' else (2.05,5.1,2.9)))[None])[0],24+(j-s[a])*7,40+(j-s[a])*8,4.6)
    if j>=s['gol']: a=T(P(-3.66,0,2.44)[None])[0]; F.texto('GOL',a[0]+180,a[1]+112,74,ate=min(1,(j-s['gol'])/5),esp=6.2)

# ================= CENA 2: a cabeçada, na pose da foto =================
KC=da_foto(FOTO['cris']['k'],FOTO['cris']['cab']); KA=da_foto(FOTO['adriano']['k'],FOTO['adriano']['cab']); KG=da_foto(FOTO['goleiro']['k'],FOTO['goleiro']['cab'])
def cena2(F,j):
    s=S2; c=s['cabeca']; ab=sv((j-c-1)/7); z=.86+(.52-.86)*ab; cx,cy=560+(251-560)*ab,250+(255-250)*ab
    if j<c: z*=1+.05*sv(j/c)
    T=Tr(1.5,0,430); Q=Tr(z,360-cx*z,330-cy*z); esp=5.6-.6*ab; ond=max(0,1-abs(j-c-5)/3.5)*.45
    H=lambda p:Q(np.asarray(p,float))
    # trave (medida na foto): 1317 px = 7,32 m
    for a,b in (((-406,478),(-406,39)),((-409,39),(914,39)),((911,39),(911,478))):
        q=T(H([a,b])); 
        if q[:,0].max()>-5 and q[:,0].min()<1085: reta(F,q[0],q[1],LILAS,5.4,ond*.5)
    M=182.
    # bola: chega da esquerda pelo alto, volta para o ângulo oposto
    if j<=c: u=(j-(c-22))/22; ball=np.array([-700,120])*(1-u)+np.array([556,57])*u+[0,-260*4*u*(1-u)*.6]
    elif j<=s['gol']: u=(j-c)/(s['gol']-c); ball=np.array([556,57])*(1-u)+np.array([-338,88])*u+[0,-14*np.sin(np.pi*u)]
    else: ball=np.array([-352,min(455,88+4.2*(j-s['gol'])**2)])
    ds=[]
    # goleiro: vem fechando, trava e voa para trás
    if j<c-3: g=np.array([20+j*2.2,470]); J=corre(j/9,-10,.45); J=mistura(J*170+g,KG,sv((j-c+13)/10)); ds.append(guarda(J,170,AMARELO))
    elif j<=c+1: ds.append('goleiro')
    else:
        u=np.clip((j-c-1)/9,0,1); J=corpo(75,4,-74*sv(u),((16,34,12),(-24,40,16)),((at(u,(0,60),(1,165)),12,at(u,(0,50),(1,24))),(at(u,(0,30),(1,150)),14,at(u,(0,50),(1,40)))))
        g=np.array([110-250*sv(u),at(j,(c+1,472),(c+4,400),(c+8,385),(c+12,470),(c+16,600))]) 
        k0=J*170+g; ds.append(guarda(mistura(KG,k0,sv((j-c-1)/3)),170,AMARELO))
    # Adriano: corre para trás e salta junto
    t=s['salto']
    if j<t-1: J=corre(j/8,-150,.6)*175+[at(j,(0,690),(t,545)),at(j,(0,520),(t,486))]; ds.append(guarda(J,175,AMARELO))
    elif j<c-4: u=(j-t+1)/(c-3-t); J=corpo(170,-2,0,((10,at(u,(0,60),(.4,20)),6),(-10,at(u,(0,60),(.4,34)),6)),((50,20,50),(30,40,40)))*175+[540,492-58*np.sin(u*1.57)]; ds.append(guarda(mistura(J,KA,sv(u*1.05)),175,AMARELO))
    elif j<=c+2: ds.append('adriano')
    else: u=np.clip((j-c-2)/6,0,1); J=corpo(-150,12,0,((12,at(u,(0,20),(.7,60),(1,26)),6),(-6,at(u,(0,20),(.7,60),(1,20)),6)),((10,24,18),(10,24,18)))*175+[at(u,(0,520),(1,500)),492]; ds.append(guarda(mistura(KA,J,sv(u*1.3)),175,AMARELO))
    # Cris
    mc=192.
    if j<t-3: J=corre(j/6.2,-130,1.12)*mc+[at(j,(0,1080),(t-3,715)),at(j,(0,640),(t-3,528))]; e=guarda(J,mc,BRANCO)
    elif j<c-6:
        u=(j-t+3)/(c-6-t+3); J=cris_salto(at(u,(0,0),(.35,.24),(1,.52)))*mc+[at(u,(0,700),(1,655)),at(u,(0,524),(.3,516),(1,420))]; e=guarda(mistura(J,KC,sv((u-.45)/.55)),mc,BRANCO)
    elif j<=c+2: e='cris'
    else:
        u=np.clip((j-c-2)/9,0,1)
        if u<1: J=cris_salto(.62+.38*u)*mc+[655+20*u,420+100*u*u]; e=guarda(mistura(KC,J,sv(u*1.5)),mc,BRANCO)
        else: k=j-c-11; J=corre(k/6.6+.1,-20 if k<4 else 10,1.,lean=5)*mc+[675+k*22,522+k*3.]; e=guarda(J,mc,BRANCO)
    out=[]
    for d in ds+[e]:
        if d is None: continue
        if isinstance(d,str):
            fl=np.array([0,-2.+abs(j-c+1.5)*1.1]) if d!='goleiro' else np.zeros(2)   # paira no ar, quase parado
            out.append(recorte(FOTO[d],Tr(z,Q.dx+fl[0]*z,Q.dy+fl[1]*z),BRANCO if d=='cris' else AMARELO)); continue
        out.append(encolhe(d,Q))
    out=[d for d in out if d is not None]; poe(F,out,T,esp,ond,True,out[-1])
    q=T(H([ball]))[0]; r=20*z*1.5; F.oval(q,r*(1+.25*ond),r*.95,BRANCO,esp,.05)
    if 0<=j-c<=4: q=T(H([[556,57]]))[0]; r=44+(j-c)*8; risca(F,q,r,r+30,5.6)
    if t+1<=j<=c+2: F.texto('CRIS',706,1345,92,ate=min(1,(j-t)/8),esp=6.4)
    if j>=s['gol']: F.texto('GOL',250,700,150,ate=min(1,(j-s['gol']+1)/8),esp=8)
def encolhe(d,Q):
    """Silhueta feita no tamanho da foto -> quadro da câmera."""
    return silhueta(Q(d['J']),d['mm']*Q.s,d['cor'])
def guarda(J,m,cor): return dict(J=J,mm=m,cor=cor)

# ================= CENA 3: o mesmo salto, do outro lado, com o Piqué na frente =================
def cena3(F,j):
    s=S3; c=s['cabeca']; T=Tr(1.5,0,430); esp=5.6; ond=max(0,.8-j/5); z=.56*(1+.004*j)
    Q=Tr(z,360-815*z,360-600*z); H=lambda p:Q(np.asarray(p,float)); g=lambda J,m,cor:silhueta(Q(J),m*z,cor)
    a,b=T(H([(250,905),(1550,1000)])); reta(F,a,b,LILAS,4.4,0,60)
    m=262.; u=np.clip(j/c,0,1); v=np.clip((j-c-1)/10,0,1); alt=(np.sin(u*1.57) if j<=c else 1-v*v); ds=[]
    J=cris_salto(at(j,(0,.2),(c-4,.5),(c,.64),(c+10,1)),yaw=74)*m+[738,930-120*alt-38*alt]; J[21]+=[6,0]; cr=g(J,m,BRANCO)
    J=corpo(74,-2,0,((-4,at(j,(0,60),(6,22),(c+7,20),(c+11,50)),6),(-10,at(j,(0,60),(6,30),(c+7,20),(c+11,50)),6)),((10,20,10),(at(j,(0,30),(8,80),(c+8,40)),18,at(j,(0,20),(8,74),(c+10,24)))))*235+[705,945-82*alt]; ad=g(J,235,AMARELO)
    J=corre(j/11,-70,.5)*285+[1345,968]; ds=[cr,ad,g(J,300,BRANCO)]
    pq=recorte(FOTO['pique'],Tr(z,Q.dx+z*(120-j*.8),Q.dy),AMARELO)
    ds=[d for d in ds+[pq] if d is not None]
    poe(F,ds,T,esp,ond,True,cr)
    if j<=c: w=j/c; ball=np.array([1900,250])*(1-w)+np.array([676,322])*w+[0,-190*4*w*(1-w)*.7]; r=27
    else: w=(j-c)/9; ball=np.array([676,322])*(1-w)+np.array([120,120])*w+[0,60*w*w]; r=27+30*w
    q=T(H([ball]))[0]; F.oval(q,r*z*1.5,r*z*1.45,BRANCO,esp,.05)
    if 0<=j-c<=4: q=T(H([[676,322]]))[0]; r=46+(j-c)*8; risca(F,q,r,r+30,5.6)

# ================= CENA 4: a comemoração (foto) e o "ops" =================
def cena4(F,j):
    T=Tr(1.5,0,430); z=at(j,(0,.98),(41,1.18)); esp=5.8; f=FOTO['comemora']; K=da_foto(f['k'],f['cab']); ch=16
    Q=Tr(z,430-300*z,380-270*z)
    u=np.clip(j/ch,0,1)
    if j<ch-1:
        J=corre(j/6.4+.12,-62,1.05,lean=8)*205; J+=[at(j,(0,430),(ch,300)),at(j,(0,520),(ch,455))]; B=mistura(J,K,sv((j-5)/(ch-6)))
        e=silhueta(Q(B),205*z,BRANCO)
    else: k=j-ch; e=recorte(f,Tr(z,Q.dx+2.5*np.sin(k*.9),Q.dy-2.5*abs(np.sin(k*.45))),BRANCO)
    # Piqué, de frente, mãos na cabeça
    w=sv((j-8)/9); J=corpo(100,at(w,(0,0),(1,9)),0,((4,6,7),(2,8,7)),((at(w,(0,4),(1,96)),at(w,(0,16),(1,124)),at(w,(0,10),(1,46))),(at(w,(0,4),(1,96)),at(w,(0,16),(1,124)),at(w,(0,10),(1,46)))),cabeca=at(w,(0,0),(1,16)))
    pq=silhueta(J*170+[128-(j*.4),585],170,AMARELO)
    poe(F,[d for d in (pq,e) if d is not None],T,esp,max(0,.7-j/6),True,e)
    if j>=17: F.texto('OPS',88,820,88,cor=AMARELO,ate=min(1,(j-16)/6),esp=6.4)
    if j>=22: F.texto("103'",560,1665,150,ate=min(1,(j-21)/8),esp=8)

# ================= final: cinco estrelas que formam a cabeçada =================
def arranjo():
    f=FOTO['cris']; b=f['b']; e=min(820/(b[2]-b[0]),1120/(b[3]-b[1])); T=Tr(e,W/2+20-e*(b[0]+b[2])/2,1010-e*(b[1]+b[3])/2); d=recorte(f,Tr(1,-300,0),BRANCO); d['m0']=1
    p=dict(peE=(570,344),peD=(650,398),mao=(738,146),cot=(566,176),cabeca=f['cab']); return d,T,{a:T(np.array(v,float)[None])[0] for a,v in p.items()}
ORD=['peE','mao','cot','peD','cabeca']
def estrelas(F,S):
    for i,nm in enumerate(ORD): F.estrela(S[nm],56*(1.18 if nm=='cabeca' else 1),ang=[.05,-.06,.04,0,-.05][i])

# ================= CENA 5: o SIIU (corre, salta girando, pousa de costas) e as estrelas que saem dele =================
POUSO=corpo(-90,-3,0,((2,5,27),(2,5,27)),((-14,6,38),(-14,6,38)))
def pose_siu(j):
    """Juntas em metros, com a altura do salto."""
    t,p=S5['salto'],S5['pouso']; a=lambda *v:at(j,*v)
    if j<t-3: return corre(j/7.2,28,1.05)
    if j<p:
        yaw=a((t-3,28),(t,40),(t+3,75),(p-2,262),(p,270))
        pe=((a((t-3,40),(t-1,52),(t+1,-4),(t+6,14),(p,10)),a((t-3,60),(t-1,88),(t+1,8),(t+6,42),(p,14)),a((t,6),(t+6,8),(p,26))),
            (a((t-3,20),(t-1,46),(t+1,-10),(t+6,-6),(p,8)),a((t-3,60),(t-1,86),(t+1,12),(t+6,58),(p,14)),a((t,6),(t+6,8),(p,26))))
        br=((a((t-3,-30),(t-1,-48),(t+2,95),(t+7,70),(p,-14)),a((t-1,30),(t+2,30),(p,6)),a((t-1,14),(t+4,42),(p,38))),
            (a((t-3,-30),(t-1,-48),(t+2,168),(t+8,160),(p,-14)),a((t-1,30),(t+2,8),(p,6)),a((t-1,14),(t+4,12),(p,38))))
        J=corpo(yaw,a((t-3,14),(t-1,28),(t+1,2),(p,-3)),0,pe,br)
        u=np.clip((j-t)/(p-t),0,1); J[:,1]-=.72*4*u*(1-u); return J
    v=j-p; ag=[1.,.75,.35,.1][v] if v<4 else 0                 # amortece o pouso e abre o peito
    return mistura(POUSO,corpo(-90,10,0,((34,62,30),(34,62,30)),((-30,12,44),(-30,12,44))),ag)
def cena5(F,j,S):
    t,p,e,vo=S5['salto'],S5['pouso'],S5['estrelas'],S5['voa']; m=238.; esp=6.2; v=j-p
    tre=np.array([[0,20],[9,-13],[-7,8],[4,-4]][v]) if 0<=v<4 else np.zeros(2)
    T=Tr(1.5,tre[0],470+tre[1]); z=1+.05*sv(v/16) if v>0 else 1.; CH=660.
    Q=Tr(z,360-360*z,CH-CH*z); J=pose_siu(j)*m+[at(j,(0,30),(t-2,305),(p,360)),CH]; J=Q(J)
    ac={'peE':17,'peD':18,'cot':19,'mao':20,'cabeca':21}; O={a:T(J[b][None])[0] for a,b in ac.items()}
    if j<vo:
        c=T(np.array([[360.,CH+10]]))[0]
        if j>=4: reta(F,(c[0]-at(j,(4,60),(14,430)),c[1]),(c[0]+at(j,(4,60),(14,430)),c[1]),LILAS,4.4)
        d=silhueta(J,m*z,BRANCO); figura(F,d,T,BRANCO,esp,0,True)
        if v>=0:                                                  # de costas para a câmera: o 7 da camisa
            n=J[[5,6]].mean(0); q=J[[11,12]].mean(0); h=.27*m*1.5*z; o=T((n*.52+q*.48)[None])[0]; F.texto('7',o[0]-.25*h,o[1]+h*.5,h,cor=BRANCO,esp=5.4)
        if t+3<=j<p-1:                                            # riscos do giro
            o=T(J[[11,12]].mean(0)[None])[0]; w=(j-t)*1.1
            for k,(rx,dy) in enumerate(((190,-90),(215,40))): g=np.linspace(w+k*2.4,w+k*2.4+1.5,18); F.linha(np.stack([o[0]+rx*np.cos(g),o[1]+dy+rx*.2*np.sin(g)],1),CREME,4.2,.6)
        if 0<=v<=5:                                               # impacto nos dois pés
            for a,sx in (('peE',-1),('peD',1)):
                for g in (.15,.55,.95): r0,r1=46+v*13,84+v*17; F.linha([O[a]+[sx*r0*np.cos(g),-r0*np.sin(g)],O[a]+[sx*r1*np.cos(g),-r1*np.sin(g)]],CREME,5.4,.5)
    if 0<=v and j<vo: k=[.72,1.12,1.04][v] if v<3 else 1.; h=318*k; F.texto('SIIU',W/2-.925*h,676+(h-318)*.35,h,esp=13)
    if j>=e:
        for i,nm in enumerate(ORD):
            if j<e+i*.8: continue
            u=np.clip((j-vo-i*.5)/6,0,1); b=1.70158; s_=1+(b+1)*(u-1)**3+b*(u-1)**2 if u>0 else 0
            r=(66 if j-e-i*.8<1 else 56)*(1.18 if nm=='cabeca' else 1); F.estrela(O[nm]*(1-s_)+S[nm]*s_,r,ang=[.05,-.06,.04,0,-.05][i]+6.283*sv(u)*(i%2*2-1))
def final(F,j,S,d,T):
    T2=Tr(T.s,T.dx+300*T.s,T.dy)
    if j>=5:
        ate=min(1,(j-4)/9); g=F.linha
        def parcial(p,cor,esp=5.,treme=.8,afina=True): p=np.asarray(p,float); g(p[:max(2,int(len(p)*ate))],cor,esp,treme,afina)
        F.linha=parcial; figura(F,d,T2,BRANCO,8.5,0,False); F.linha=g
    u=min(1,(j+1)/11)
    qd=T(np.array([[655,205]],float))[0]; om=T(np.array([[634,112]],float))[0]
    for L in ([S['peE'],qd,S['peD']],[qd,om,S['cabeca']],[S['cot'],om,S['mao']]):
        L=np.array(L); s=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]; v=np.linspace(0,s[-1]*min(1,u*1.6),60); F.linha(np.stack([np.interp(v,s,L[:,0]),np.interp(v,s,L[:,1])],1),LILAS,3.6,.9)
    if j>=9: q=T(np.array([[553,52]],float))[0]; F.oval(q,20*T.s,19*T.s,CREME,7,.05)

def desenha(i):
    tk,n=R[i]; F=Folha(1000+i); fundo=PAP[(i*5+i//7)%len(PAP)] if PAP else papel(i)
    if tk<=4: (cena1,cena2,cena3,cena4)[tk-1](F,n)
    else:
        d,T,S=arranjo()
        if tk==5: cena5(F,n,S)
        else: final(F,n,S,d,T); estrelas(F,S)
    im=F.sai(fundo); m=cv2.resize(MOSCA,(150,int(MOSCA.shape[0]*150/MOSCA.shape[1])),interpolation=cv2.INTER_AREA); h=m.shape[0]; a=m[...,3:]/255.; x=W-56-150
    im[150:150+h,x:x+150]=(im[150:150+h,x:x+150]*(1-a)+m[...,:3]*a).astype(np.uint8); cv2.imwrite(f'{SAI}/{i:04d}.png',im); return i
PAP=[]
if __name__=='__main__':
    cv2.setNumThreads(1); os.makedirs(SAI,exist_ok=True); PAP=[papel(s) for s in range(9)]; qs=[int(x) for x in sys.argv[2:]] or range(len(R))
    print(len(R),'desenhos',len(R)/12,'s; cenas em',[(a,[k for k,(b,_) in enumerate(R) if b==a][0]) for a in range(1,7)])
    with Pool(4) as p: list(p.imap_unordered(desenha,qs,4))
