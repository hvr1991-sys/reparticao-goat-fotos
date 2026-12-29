"""Instrumentos da trilha do render 3D (metais graves, coro masculino, tambores de guerra e caixa), usados na mescla de trilha.py."""
import numpy as np
from scipy.signal import butter, sosfilt
R=48000; rng=np.random.default_rng(7)
hz=lambda m:440*2**((m-69)/12); T=lambda d:np.arange(int(R*d))/R
def fl(x,tipo,f,o=2): return sosfilt(butter(o,np.array(f)/(R/2),tipo,output='sos'),x)
def env(n,a,r,d=None):
    e=np.ones(n); a=int(a*R); r=int(r*R); e[:a]=np.linspace(0,1,a)**.7; e[-r:]*=np.linspace(1,0,r)**1.6; return e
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
def caixa(d=.45): t=T(d); return np.tanh((fl(rng.normal(0,1,len(t)),'high',1300)*np.exp(-t*16)*.8+np.sin(2*np.pi*190*t)*np.exp(-t*28))*1.3)*env(len(t),.001,.05)
