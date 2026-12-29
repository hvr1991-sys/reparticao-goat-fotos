"""Trilha original da vinheta: mescla do phonk (batida, 808, cowbell, torcida) com a trilha do render 3D (epico.py: metais, coro, tambores de guerra), 120 BPM, ré menor, um tema só. Batida, 808, cowbell e metais sintetizados aqui; pancadas e torcida do banco do dono. Saída: som.wav a −14 LUFS."""
import numpy as np, subprocess, glob, os, wave
from scipy.signal import butter, sosfilt, fftconvolve
import epico as E
R=48000; N=8*R; BK="../../sfx"; S=.125; rng=np.random.default_rng(7)
T=lambda d:np.arange(int(d*R))/R
hz=lambda m:440*2**((m-69)/12)
fl=lambda x,tipo,f,o=2:sosfilt(butter(o,np.array(f)/(R/2),tipo,output="sos"),x,axis=0)
def borda(x,a=.001,r=.03):
    e=np.ones(len(x)); a,r=max(1,int(a*R)),int(r*R); e[:a]=np.linspace(0,1,a); e[-r:]*=np.linspace(1,0,r)**1.5; return x*(e[:,None] if x.ndim>1 else e)
def poe(b,x,t,g=1.,pan=0.):
    if x.ndim==1: x=np.stack([x*min(1,1-pan),x*min(1,1+pan)],1)
    i=int(round(t*R)); n=min(len(x),len(b)-i); b[i:i+n]+=x[:n]*g
def bumbo(d=.34,f=50): t=T(d); p=2*np.pi*np.cumsum(f*(1+5.5*np.exp(-t*55)+.8*np.exp(-t*14)))/R; return borda(np.tanh(np.sin(p)*np.exp(-t*7)*4.5+fl(rng.normal(0,1,len(t)),"high",2500)*np.exp(-t*220)*1.2),.0005,.05)
def b808(m,d,ate=None):   # grave saturado: os harmônicos fazem ele aparecer também no celular
    t=T(d); n=m+(0 if ate is None else (ate-m)*np.clip((t/d-.45)/.4,0,1)); p=2*np.pi*np.cumsum(hz(n)*(1+1.5*np.exp(-t*50))*np.ones_like(t))/R
    x=np.sin(p)*np.exp(-t*.9); return borda(.75*np.tanh(x*2.2)+.42*fl(np.tanh(x*14+.5),"band",(110,2400)),.002,.05)
def palma(d=.3): t=T(d); e=sum(np.exp(-np.maximum(0,t-a)*(130 if a<.02 else 17))*(t>=a) for a in(0,.009,.018,.026)); return borda(np.stack([np.tanh(fl(rng.normal(0,1,len(t)),"band",(900,7500))*e*1.7) for _ in"ab"],1)+(np.sin(2*np.pi*195*t)*np.exp(-t*30)*.6)[:,None])
def chim(d=.05): t=T(d); return borda(fl(rng.normal(0,1,len(t)),"high",7500,4)*np.exp(-t*75))
def sino(m,d=.30):   # cowbell de phonk: duas quadradas desafinadas, filtradas e saturadas
    t=T(d); f=hz(m); q=lambda k:np.tanh(6*np.sin(2*np.pi*f*k*t)); x=fl(q(1)+.8*q(1.483),"band",(f*.8,min(9000,f*7))); return borda(np.tanh(x*(np.exp(-t*30)*1.4+np.exp(-t*8)*.8)*1.5),.0008,.05)
def metal(ms,d,abre=.05,cai=2.2):   # "braam": serras graves desafinadas, saturadas, filtro abrindo
    t=T(d); o=np.zeros((len(t),2))
    for m in ms:
        for i,c in enumerate((-.09,-.03,.04,.1)):
            p=(np.cumsum(hz(m+c)*(1-.025*np.exp(-t*30)))/R+rng.uniform())%1; s=2*p-1; pan=(-.7,.5,-.4,.7)[i]; o+=np.stack([s*(1-pan),s*(1+pan)],1)/2
    o/=np.sqrt(len(ms)*2); a=np.clip(t/abre,0,1)**.8*(.35+.65*np.exp(-t*cai)); a=a[:,None]
    return borda(np.tanh((fl(o,"low",420,2)*1.5+fl(o,"low",2600,2)*a*1.5)*1.9),.004,min(.3,d*.35))
C={}; TC0=50   # segundo da gravação da torcida em que ela está mais cheia
def banco(nome,d,ini=None):   # efeito do banco alinhado no ataque, pico 1, sempre com fim em fade
    f=[x for x in glob.glob(BK+"/**/*.mp3",recursive=True) if os.path.basename(x).split("_byE")[0].replace(".mp3","")==nome]; assert f,nome
    if nome not in C: C[nome]=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-t","75","-i",f[0],"-ac","2","-ar",str(R),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
    a=C[nome]; i=int(ini*R) if ini is not None else max(0,int(np.argmax(np.abs(a).max(1)>.45*np.abs(a).max()))-int(.004*R)); x=a[i:i+int(d*R)]; return borda(x/np.abs(x).max(),.003,len(x)/R*.45)
bt,gr,mu,fx,tc,ep,tg=(np.zeros((N+3*R,2)) for _ in range(7))   # batida, grave, música, efeitos, torcida, metais e coro do 3D, tambores de guerra
def pancada(t,g=1,d=1.6,extra=()):
    poe(fx,fl(banco("Cinematic Impacto4",d),"high",35),t,.75*g); poe(fx,fl(banco("Impacto Distorcido3",min(d,1.4)),"high",70),t,.8*g)
    for n in extra: poe(fx,banco(n,d),t,.7*g)
# 0–1 s: ignição. coração, engrenagens e subida que para seca
for t,g in((.13,.8),(.5,.55),(.75,.7)): poe(bt,bumbo(.3,44),t,g)
for i,t in enumerate((.24,.30,.36,.42,.62,.68,.74,.80)): poe(fx,fl(palma(.07),"high",2200),t,.35+.05*i,(-1)**i*.5)
u=T(.82); poe(mu,fl(metal([38,26],.82,.8,0),"high",60)*(u/.82)[:,None]**1.6,.13,.55)
sw=rng.normal(0,1,(len(u),2)); poe(fx,borda(fl(sw,"band",(1200,7000))*(u/.82)[:,None]**3,.01,.02),.13,.30)
# 1–2,76 s e 3,5–4,84 s: batida. passo = 1/16
def batida(t0,passos,palmas,notas,melodia,oit=0,g=1.):
    for k in passos: poe(bt,bumbo(),t0+k*S,1.*g)
    for k in palmas: poe(bt,palma(),t0+k*S,.62*g)
    for k,m,n in notas: poe(gr,b808(m,n*S),t0+k*S,.68*g)
    for k,m in melodia:
        poe(mu,sino(m+oit),t0+k*S,.50*g,.25*(-1)**k)
        if oit: poe(mu,sino(m),t0+k*S,.32*g,-.3*(-1)**k)
    for k in range(int(max(passos))+1): poe(bt,chim(),t0+k*S,.22 if k%2 else .34,.4)
pancada(1.,.9)
batida(1.,(0,3,6,8,11),(4,),((0,26,3),(3,26,3),(6,29,2),(8,29,3),(11,31,1)),((0,74),(1,74),(2,74),(3,77),(4,79),(5,74),(6,77),(7,74),(8,80),(9,74),(10,79),(11,77)))
poe(mu,metal([38,26,45],.45),1.,.25); poe(mu,metal([41,29,48],.4),2.,.22)
for i in range(4): h=2.5+.0625*i; poe(bt,bumbo(.09,56+i*9),h,.95); poe(bt,palma(.09),h,.45+.1*i); poe(mu,sino((75,77,79,80)[i],.09),h,.5); poe(fx,banco("Shutter Câmera%d"%(i+2),.07),h,.35)
# 2,5–3,5 s: subida contínua até a explosão. A música nunca para aqui (o dono ouviu o silêncio que havia como erro de emenda): tudo na grade e soando até a queda
sobe=lambda d,p=2:(T(d)/d)[:,None]**p
poe(gr,b808(27,.27),2.5,.6); poe(gr,b808(26,.78,38),2.75,.72)
for t,g in((2.75,1.),(3.,1.),(3.25,.95)): poe(bt,bumbo(.24),t,g)
for i in range(12):   # rufo: 1/16 e depois 1/32, crescendo
    h=2.75+.125*i if i<4 else 3.25+.03125*(i-4); poe(bt,palma(.11 if i<4 else .05),h,(.26+.05*i) if i<4 else .24+.035*(i-4),.15*(-1)**i)
for k,n in enumerate((74,74,77,79,80,81)): poe(mu,sino(n,.3),2.75+k*S,.36+.03*k,.25*(-1)**k)
pancada(3.,.4,1.); poe(mu,metal([26,38,45],.78,.5,0)*(.3+.7*sobe(.78)),2.75,.65)
d=.77; poe(fx,borda(fl(rng.normal(0,1,(int(d*R),2)),"band",(900,8000))*sobe(d,2.5),.02,.03),2.75,.30)   # vento que emenda na pancada
poe(tc,banco("Grito Publico",1.6,TC0)[:int(d*R)]*sobe(d)*np.minimum(1,(d-T(d))/.03)[:,None],2.75,.6)
# 3,5 s: explosão
pancada(3.5,1.25,2.2,("Hit Orquestra Épico","Impacto Épico")); poe(mu,metal([26,38,45,50],.95,.02),3.5,.5)
batida(3.5,(0,3,4,6,8,9),(4,8),((0,26,3),(3,26,1),(4,29,2),(6,31,2),(8,34,1),(9,33,2.9)),((0,74),(1,74),(2,77),(3,74),(4,81),(5,79),(6,77),(7,79),(8,82),(9,81),(10,77)),12,1.1)
poe(tc,banco("Grito Publico",2.2,TC0),3.5,.7); poe(tc,banco("Gritos Comemorando2",2.2,.9),3.5,.6)
for t in(4.,4.25,4.5): poe(fx,fl(banco("Impacto Distorcido3",.35),"high",120),t,.45)
# 4,625–5 s: ponte sem buraco até a primeira palavra
poe(mu,metal([33,45],.27,.2,0)*(.4+.6*sobe(.27)),4.74,.6); poe(fx,borda(fl(rng.normal(0,1,(int(.27*R),2)),"band",(900,8000))*sobe(.27),.01,.03),4.74,.28)
for i in range(4): poe(bt,palma(.055),4.75+i*.0625,.28+.09*i)
# 5–6 s: uma pancada por palavra, subindo de tom, com rufo no fim
for i,(t,m) in enumerate(((5.,26),(5.25,29),(5.5,31),(5.75,32))):
    poe(bt,bumbo(.24,50),t,1.1); poe(bt,palma(.22),t,.6); poe(gr,b808(m,.235),t,.85); poe(mu,metal([m,m+12,m+19],.235,.01),t,.42+.04*i); poe(mu,sino(m+48,.2),t,.5); poe(mu,sino(m+60,.2),t,.35); poe(fx,banco("Impacto Distorcido3",.24),t,.6+.07*i)
for i in range(4): poe(bt,palma(.055),5.75+i*.0625,.35+.12*i)
# 6 s: título. a maior pancada, torcida e o tema ecoando até sumir
pancada(6.,1.5,2.,("Impacto Épico","Hit Orquestra Épico")); poe(bt,bumbo(.5,46),6.,1.3); poe(gr,b808(26,1.7),6.,.95); poe(mu,metal([26,38,45,50,57],1.75,.02,1.2),6.,.6); poe(tc,banco("Grito Publico",2.,TC0+2.3),6.,.8); poe(tc,banco("Gritos Comemorando2",2.,.9),6.,.6)
for k,m,g in((0,86,1),(2,86,.8),(3,89,.75),(4,91,.7),(6,89,.6),(8,92,.45),(9,91,.35),(10,86,.28)): poe(mu,sino(m,.35),6.+k*S,.72*g,.3*(-1)**k); poe(mu,sino(m-12,.35),6.+k*S,.55*g,-.3*(-1)**k)
for k in(6,): poe(bt,bumbo(),6+k*S,.8); poe(bt,palma(),6+k*S+.25,.5)
# ---------- camada do render 3D: o mesmo tema nos metais, coro nas quedas, tambores de guerra por baixo da batida
poe(tg,E.tambor(48,1.3,1.2),.13,.8); poe(ep,E.metal([38,26],.85,.55),.13,.8); poe(fx,banco("HUD Boom",1.),.1,.45)
for t,f,g in((1.,58,1),(1.5,74,.6),(1.75,74,.5),(2.,58,.95),(2.5,66,.7)): poe(tg,E.tambor(f),t,g,.2*(-1)**int(t*4))
for t,n,d in((1.,38,.27),(1.25,38,.13),(1.375,41,.13),(1.5,43,.27),(1.75,41,.25),(2.,44,.27),(2.25,43,.13),(2.375,41,.13),(2.5,39,.26)): poe(ep,E.metal([n,n-12,n+7],d,1),t,.95)
poe(ep,E.coro([50,57],.5,"o"),1.,.7); poe(ep,E.coro([53,56,60],.5,"a"),2.,.8)
for t,g in((2.75,.8),(3.,1.),(3.25,.8),(3.375,.7)): poe(tg,E.tambor(48,.6,1.3),t,g)
poe(ep,E.coro([50,57,62],.78,"a",.3)*(.45+.55*sobe(.78,1)),2.75,1.4); poe(ep,E.metal([38,26],.78,.75)*(.45+.55*sobe(.78,1)),2.75,.85)
poe(tg,E.tambor(46,1.3,1.4),3.5,1.2); poe(tg,E.caixa(.6),3.5,.35); poe(ep,E.metal([38,26,45,50,53],1.0,1),3.5,1.15); poe(ep,E.coro([50,53,57,62],1.0,"a",.03),3.5,1.3)
for t,g in((4.,.9),(4.25,.7),(4.5,.9),(4.625,.6)): poe(tg,E.tambor(60),t,g)
for t,n,d in((4.5,46,.13),(4.625,45,.22)): poe(ep,E.metal([n,n-12,n+7],d,1),t,1.); poe(ep,E.coro([n+4,n+12],d,"a",.02),t,.8)
poe(ep,E.coro([57,64],.3,"a",.08),4.72,1.1); poe(ep,E.metal([33,45],.28,.7),4.73,.7)
for i,(t,m) in enumerate(((5.,26),(5.25,29),(5.5,31),(5.75,32))):   # sobe junto com as palavras
    poe(tg,E.tambor(50+4*i,.6,1.3),t,.9); poe(ep,E.metal([m+12,m,m+19],.24,1),t,.9+.08*i); poe(ep,E.coro([m+24,m+31],.24,"a",.02),t,.75+.1*i)
poe(tg,E.tambor(42,1.6,1.6),6.,1.35); poe(tg,E.caixa(.7),6.,.4); poe(ep,E.metal([38,26,45,50,57],1.8,1),6.,1.25); poe(ep,E.coro([50,57,62,65],1.85,"a",.02),6.,.95)
# mixagem: a música abre espaço para cada bumbo; sala só na música e nas pancadas
tt=np.arange(N+3*R)/R; dk=np.ones(len(tt))
for h in(1,1.375,1.75,2,2.375,2.75,3,3.25,3.5,3.875,4,4.25,4.5,4.625,5,5.25,5.5,5.75,6,6.75): dk*=1-.55*np.exp(-np.maximum(0,tt-h)*16)*(tt>=h-.004)
K_EP,K_TG=1.45,.75   # quanto da trilha do 3D entra na mescla (metais e coro; tambores)
t=T(1.8); IR=np.stack([fl(rng.normal(0,1,len(t)),"band",(250,6500))*np.exp(-t*3.6) for _ in"ab"],1); IR/=np.sqrt((IR**2).sum(0))
sala=lambda b,g:b+g*np.stack([fftconvolve(b[:,c],IR[:,c])[:len(b)] for c in(0,1)],1)
m=sala(mu,.16)*dk[:,None]*.80+gr*.80*(1-(1-dk)*.5)[:,None]+bt*1.0+(sala(ep,.34)*K_EP*(.35+.65*dk)[:,None]+sala(tg,.18)*K_TG)+sala(fx,.10)*.60+fl(tc,"band",(250,9000))*(.45+.55*dk)[:,None]*.75
vz=np.ones(len(tt))   # respiro antes das quedas: só abaixa (nunca silêncio total, que soa como falha), em rampa de 20 ms
for a,b,v in((.955,.99,.3),(3.44,3.485,.45),(4.955,4.985,.5),(5.955,5.988,.35)): vz[(tt>a)&(tt<b)]=v
k=np.hanning(int(.02*R)); m*=np.convolve(vz,k/k.sum(),"same")[:,None]
m*=np.interp(tt,(0,.99,1,2.75,3.45,3.5,4.9,4.99,5,5.99,6,8),(1.05,1.05,.84,.80,.92,1.12,1.12,1,1,1.12,1.35,1.35))[:,None]   # degraus: as quedas de 3,5 e 6 s são as mais fortes
if os.environ.get("STEMS"): np.savez(os.environ["STEMS"],ep=sala(ep,.34)*K_EP,tg=sala(tg,.18)*K_TG,mu=sala(mu,.16)*.8,gr=gr*.8,bt=bt,fx=sala(fx,.1)*.6)
m=fl(m,"high",32)[:N]; m+=.55*fl(m,"band",(700,3800)); m/=np.quantile(np.abs(m),.9995); m=np.tanh(m*.8); q=int(.8*R); m[-q:]*=(np.cos(np.linspace(0,np.pi/2,q))**1.3)[:,None]; m/=np.abs(m).max()*1.05
w=wave.open("bruto.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((m*32767).astype("<i2").tobytes()); w.close()
g=0
for _ in range(5):
    subprocess.run(["ffmpeg","-v","error","-y","-i","bruto.wav","-af",f"treble=g=2.5:f=3500,volume={g}dB,alimiter=limit=0.84:attack=1.5:release=50:level=0,aresample=48000","-t","8","som.wav"],check=True)
    l=float([y for y in subprocess.run(["ffmpeg","-i","som.wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr.split("\n") if " I: " in y][-1].split()[1]); g+=-14-l
print("LUFS",l); assert abs(l+14)<.3
