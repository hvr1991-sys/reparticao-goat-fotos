"""Trilha original (trap épico: metais graves, coro masculino, tambores de guerra, 808; 120 BPM, ré menor) + efeitos do banco do dono. Saída: assets/som.wav"""
import numpy as np, subprocess, os, glob
from scipy.signal import butter, sosfilt, fftconvolve
A=os.path.dirname(os.path.abspath(__file__)); BK=os.path.abspath(A+'/../../sfx'); R=48000; D=8.0; N=int(R*D); rng=np.random.default_rng(7)
hz=lambda m:440*2**((m-69)/12); T=lambda d:np.arange(int(R*d))/R
def fl(x,tipo,f,o=2): return sosfilt(butter(o,np.array(f)/(R/2),tipo,output='sos'),x)
def bus(): return np.zeros((N+R*4,2))
def poe(b,x,t,g=1,pan=0):
    i=int(t*R); 
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    n=min(len(x),len(b)-i); b[i:i+n]+=x[:n]*g
def env(n,a,r,d=None):
    e=np.ones(n); a=int(a*R); r=int(r*R); e[:a]=np.linspace(0,1,a)**.7; e[-r:]*=np.linspace(1,0,r)**1.6; return e
def serra(f,t,det=0,ph=0):   # serra com poucos harmônicos falsos: soma aditiva
    s=np.zeros_like(t); K=int(min(40,9000/f)); p=2*np.pi*np.cumsum(f*(1+det)*np.ones_like(t))/R+ph
    for k in range(1,K+1): s+=np.sin(k*p)/k
    return s
def metal(notas,d,forte=1.):
    t=T(d); o=np.zeros((len(t),2))
    for n in notas:
        for i,dt in enumerate((-.004,-.0015,.0018,.0045)):
            v=1+.0025*np.sin(2*np.pi*4.8*t+i); s=np.zeros_like(t); f=hz(n)*(1+dt); p=2*np.pi*np.cumsum(f*v*(1-.03*np.exp(-t*45)))/R+rng.uniform(0,6)
            br=np.minimum(1,t/.05)*(.55+.45*np.exp(-t*3)) 
            for k in range(1,int(min(26,5200/f))+1): s+=np.sin(k*p)/k**(.75+.9*(1-br*forte))
            pan=(-.6,.6,-.25,.25)[i]; o[:,0]+=s*(1-pan)/2; o[:,1]+=s*(1+pan)/2
    o=np.tanh(o*.45*forte/np.sqrt(len(notas))); return o*env(len(t),.018,min(.22,d*.4))[:,None]*.6
def coro(notas,d,vog='a',at=.06):
    t=T(d); o=np.zeros((len(t),2)); F={'a':[(650,90,1),(1080,110,.55),(2500,180,.16)],'o':[(430,80,1),(820,100,.42),(2400,180,.08)]}[vog]
    for n in notas:
        for i in range(7):
            f=hz(n)*(1+rng.normal(0,.0045)); v=1+.006*np.sin(2*np.pi*rng.uniform(4.6,5.8)*t+rng.uniform(0,6)); p=2*np.pi*np.cumsum(f*v)/R+rng.uniform(0,6); s=np.zeros_like(t)
            for k in range(1,int(3600/f)+1):
                h=k*f; g=sum(a/(1+((h-c)/w)**2) for c,w,a in F)+.012; s+=g*np.sin(k*p+rng.uniform(0,6))
            s=np.concatenate([np.zeros(int(rng.uniform(0,.025)*R)),s])[:len(t)]; pan=rng.uniform(-.8,.8); o[:,0]+=s*(1-pan)/2; o[:,1]+=s*(1+pan)/2
    o+=np.stack([fl(rng.normal(0,1,len(t)),'band',(600,3000)) for _ in(0,1)],1)*.10*np.exp(-t*9)[:,None]*len(notas); return o*env(len(t),at,min(.35,d*.45))[:,None]*.30/np.sqrt(len(notas))
def tambor(f=62,d=1.,s=1.):
    t=T(d); p=2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t*38)))/R; x=np.sin(p)*np.exp(-t*5.5)+.5*np.sin(1.59*p)*np.exp(-t*11)+fl(rng.normal(0,1,len(t)),'band',(180,1800))*np.exp(-t*38)*.9; return np.tanh(x*1.5*s)*env(len(t),.001,.1)
def b808(n,d,desl=None):
    t=T(d); f=hz(n)*np.ones_like(t)
    if desl is not None: k=np.clip((t-d*.55)/(d*.3),0,1); f=hz(n+(desl-n)*k)
    p=2*np.pi*np.cumsum(f*(1+2*np.exp(-t*60)))/R; return np.tanh(np.sin(p)*2.0*np.exp(-t*1.1))*env(len(t),.002,.06)
def caixa(d=.45): t=T(d); return np.tanh((fl(rng.normal(0,1,len(t)),'high',1300)*np.exp(-t*16)*.8+np.sin(2*np.pi*190*t)*np.exp(-t*28))*1.3)*env(len(t),.001,.05)
def chim(d=.06): t=T(d); return fl(rng.normal(0,1,len(t)),'high',7000,4)*np.exp(-t*70)*env(len(t),.001,.01)
def sfx(nome,ini,dur,fi=.01,fo=.25,rev=False):
    f=[g for g in glob.glob(BK+'/*/*.mp3') if os.path.basename(g).split('_byE')[0].replace('.mp3','')==nome][0]
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ini),'-t',str(dur),'-i',f,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float).copy()
    if rev: a=a[::-1].copy()
    a/=np.sqrt((a**2).mean(1)).reshape(-1)[:].max()+1e-9; return a*env(len(a),fi,fo)[:,None]
dr,mu,fx=bus(),bus(),bus()
# --- ativação (0–1 s)
poe(dr,tambor(48,1.3,1.2),.13,.75); poe(dr,b808(26,.95),.13,.55)
poe(fx,sfx('HUD Boom',.03,1.05),.05,.5); poe(fx,sfx('Whoosh Tec Curto',.35,1.2,.05),.14,.32); poe(fx,sfx('Whoosh Metal Curto',.75,1.5,.15,.4),.10,.24)
for i,t in enumerate((.24,.30,.36,.42,.62,.68,.74,.80)): poe(fx,fl(caixa(.09),'band',(1500,5200)),t,.30,(-1)**i*.4)   # engrenagens
poe(mu,metal([38,26],.85,.55),.15,.32); poe(fx,sfx('Impacto Hit4',.02,1.2,.02,.05,True)[-int(.62*R):]*np.linspace(0,1,int(.62*R))[:,None]**2,.38,.40)
# --- central (1–3 s): tema em toques curtos
BT=.5
for b,g in((1.,1),(1.5,.6),(1.75,.5),(2.,.9),(2.5,.7)): poe(dr,tambor(58 if g>.8 else 74),b,.72*g,.15*(-1)**int(b*4))
poe(dr,b808(26,.95),1.,.62); poe(dr,b808(29,.45,31),2.,.62); poe(dr,b808(31,.24),2.5,.55); poe(dr,caixa(),1.5,.42); poe(dr,caixa(),2.5,.5)
for i in range(14):
    t=1+i*.125; poe(dr,chim(),t,.20 if i%2==0 else .13,.35)
for i in range(6): poe(dr,chim(),2.25+i*BT/12,.12+.02*i,-.35)
for t,n,d in((1.,38,.22),(1.25,38,.11),(1.375,41,.11),(1.5,43,.22),(1.75,41,.2),(2.,44,.22),(2.25,43,.11),(2.375,41,.11),(2.5,39,.25)): poe(mu,metal([n,n-12,n+7],d+.05,1),t,.50)
poe(mu,coro([50,57],.5,'o'),1.,.55); poe(mu,coro([51,58],.5,'a'),2.,.6)
poe(fx,sfx('Whoosh Médio',1.95,1.5,.15,.3),.30,.5); 
for t,n,i,d,p in((1.18,'Whoosh Curto',.25,.9,-.6),(1.62,'Whoosh Swipe11',.35,.9,.6),(2.02,'Whoosh Curto',.25,.9,.6)): poe(fx,sfx(n,i,d,.06),t,.26,p)
poe(fx,sfx('Impacto Hit4',.02,1.6,.004,.5),1.,.34)
# --- porta e revelação (vazio curto antes da queda)
poe(fx,sfx('Transição Profunda',.9,1.7,.2,.4),2.02,.42); poe(dr,tambor(44,1.1,1.3),2.93,.62); poe(fx,sfx('Whoosh Metal Curto',.6,1.5,.1,.4),2.62,.30); poe(mu,coro([50,57],.50,'o',.35),2.98,.5)
H=3.5
poe(fx,sfx('Cinematic Impacto3',.10,3,.002,1.),H-.02,.62); poe(fx,sfx('Impacto Hit2',.05,2.4,.002,.9),H-.02,.42); poe(dr,tambor(46,1.4,1.4),H,1.); poe(dr,b808(26,.95),H,.72); poe(dr,caixa(.6),H,.35)
poe(mu,metal([38,26,45,50,53],1.02,1),H,.72); poe(mu,coro([50,53,57,62],1.05,'a',.03),H,1.0)
for b,g in((4.,.8),(4.25,.6),(4.5,.75)): poe(dr,tambor(60),b,.7*g)
poe(dr,b808(29,.5,24),4.5-.0,.6); poe(dr,caixa(),4.,.45)
for i in range(8): poe(dr,chim(),3.75+i*.125,.16,.35)
for t,n,d in((4.5,39,.12),(4.625,41,.14)): poe(mu,metal([n,n-12,n+7],d+.05,1),t,.5)
rs=sfx('Cinematic Impacto3',.12,1.0,.01,.01)[::-1]; poe(fx,rs[-int(.45*R):]*np.linspace(0,1,int(.45*R))[:,None]**1.5,4.48,.42)
poe(fx,sfx('Faiscas',.6,1.4,.02,.6),H,.12)
# --- íris fecha, título, logo
poe(fx,sfx('Impacto Curto',.40,1.6,.002,.6),4.99,.5); poe(dr,tambor(50,.9,1.3),5.,.85); poe(dr,b808(26,.24),5.,.6)
poe(dr,tambor(66),5.25,.7); poe(dr,caixa(),5.25,.4); poe(mu,metal([41,29,48],.22),5.25,.55); poe(fx,sfx('Whoosh Curto',.25,.8,.05),4.92,.26)
poe(dr,tambor(48,1.2,1.4),5.5,.95); poe(dr,b808(29,.45),5.5,.7); poe(mu,metal([39,27,46,51],.42),5.5,.7); poe(mu,coro([51,55,58],.45,'a',.02),5.5,.85); poe(fx,sfx('Impacto Hit4',.02,2.,.002,.8),5.49,.5); poe(fx,sfx('Whoosh Curto',.25,.8,.05),5.17,.28)
for i in range(6): poe(dr,chim(),5.75+i*BT/12,.10+.025*i,.3); 
poe(dr,tambor(70),5.75,.45)
F=6.0
poe(fx,sfx('Impacto Grave',.03,2.0,.002,1.3),F-.01,.62); poe(fx,sfx('Cinematic Impacto3',.10,2,.002,1.2),F-.02,.6); poe(dr,tambor(42,1.6,1.6),F,1.15); poe(dr,b808(26,1.9),F,.8); poe(dr,caixa(.7),F,.42)
poe(mu,metal([38,26,45,50,57],1.7,1),F,.82); poe(mu,coro([50,57,62,65],1.85,'a',.02),F,1.15); poe(fx,sfx('Whoosh Swipe11',.3,1.,.2,.4),6.22,.10); poe(fx,sfx('Faiscas',.6,1.6,.02,.8),F,.10)
# sala grande
t=T(2.4); IR=np.stack([fl(rng.normal(0,1,len(t)),'band',(140,5200))*np.exp(-t*2.6) for _ in(0,1)],1); IR[:int(.018*R)]=0; IR/=np.sqrt((IR**2).sum(0))
def rev(b,g): return b+g*np.stack([fftconvolve(b[:,c],IR[:,c])[:len(b)] for c in(0,1)],1)
# a trilha abaixa um instante em cada pancada para o impacto aparecer
dk=np.ones(len(mu)); tt=np.arange(len(mu))/R
for h,p in((3.5,.35),(5.,.4),(5.5,.3),(6.,.35)): dk*=1-p*np.exp(-np.maximum(0,tt-h)*14)*(tt>=h-.005)
vz=1-.93*((tt>2.76)&(tt<2.91))-.96*((tt>3.36)&(tt<3.485))-.93*((tt>4.84)&(tt<4.985)); k=int(.012*R); vz=np.convolve(vz,np.ones(k)/k,'same')   # vazios antes das quedas
mx=(rev(mu,.42)*dk[:,None]*1.0+rev(dr,.20)*.95+rev(fx,.10)*.62)*vz[:,None]
mx=fl(mx.T,'high',28).T[:N]; mx=np.tanh(mx*.62)/.62
e=np.ones(N); q=int(.9*R); e[-q:]=np.cos(np.linspace(0,np.pi/2,q))**1.3; e[:int(.05*R)]=0; mx*=e[:,None]; mx/=np.abs(mx).max()*1.12
import wave
w=wave.open('/tmp/w/bruto.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((mx*32767).astype('<i2').tobytes()); w.close()
S='/tmp/w/bruto.wav'; O=A+'/assets/som.wav'; g=0
for _ in range(4):   # leva a −14 LUFS com limitador (pico −1,2 dB)
    subprocess.run(['ffmpeg','-v','error','-y','-i',S,'-af',f'bass=g=-2.5:f=90,treble=g=4:f=3000,volume={g}dB,alimiter=limit=0.84:attack=2:release=60:level=0,aresample=48000','-t','8',O],check=True)
    l=float([x for x in subprocess.run(['ffmpeg','-i',O,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('\n') if ' I: ' in x][-1].split()[1]); print('LUFS',l,'ganho',round(g,1)); g+=-14-l
