"""Soma à trilha original os efeitos dos golpes novos (banco do dono) e leva a −14 LUFS."""
import numpy as np,subprocess,glob,os,wave
R=48000;N=8*R;BK="../../sfx"
def le(f,ss=0,d=8): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(ss),"-t",str(d),"-i",f,"-ac","2","-ar",str(R),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float).copy()
m=np.zeros((N,2)); b=le("som0.flac"); m[:len(b)]=b[:N]; e=np.zeros((N+R*3,2))
def sfx(nome,t,dur,g,pan=0):   # o pico do efeito cai em t; começa do início do som e termina em fade
    f=[x for x in glob.glob(BK+"/*/*.mp3") if os.path.basename(x).split("_byE")[0]==nome]; assert f,nome
    a=le(f[0]); v=np.abs(a).max(1); q=int(np.argmax(v>.5*v.max())); ini=max(0,q-int(.12*R)); a=a[ini:ini+int(dur*R)]; q-=ini; a/=np.abs(a).max()
    k=min(int(.012*R),q or 1); a[:k]*=np.linspace(0,1,k)[:,None]; z=int(len(a)*.5); a[-z:]*=(np.linspace(1,0,z)**1.5)[:,None]; i=max(0,int(t*R)-q); e[i:i+len(a)]+=a*g*np.array([1-max(0,pan),1+min(0,pan)])
sg="Transição Digital"
L=[("Futurista Click3",.12,.5,.16)]+[("Futurista Click%d"%(2+i%7),t,.25,.13,(-1)**i*.5) for i,t in enumerate((.24,.30,.36,.42,.62,.68,.74,.80))]
L+=[("Whoosh Curto",1.02,.8,.34),("Reverb Glitchado Curto",1.5,.4,.26),("HUD Scanner Curto",1.80,.45,.20),("Whoosh Curto",1.98,.8,.32,.3)]
L+=[("Shutter Câmera%d"%n,t,.22,.30,p) for n,t,p in((2,2.5,-.4),(3,2.565,.4),(4,2.63,-.4),(5,2.695,.4))]
L+=[("Reverb Glitchado Curto",4.,.4,.24),("Whoosh Curto",4.25,.5,.22,-.4),("Reverb Glitchado Curto",4.5,.4,.22),("Impacto Curto",5.75,1.0,.30),("Whoosh Swipe11",6.98,.9,.16,.3)]
for x in L: sfx(*x)
vz=np.ones(N);tt=np.arange(N)/R
for a_,b_ in((2.79,2.91),(3.37,3.485),(4.87,4.985)): vz-=.95*((tt>a_)&(tt<b_))   # respiro antes das quedas
k=int(.012*R);vz=np.convolve(vz,np.ones(k)/k,"same")
x=m+e[:N]*.8*vz[:,None]; x[-int(.5*R):]*=np.linspace(1,0,int(.5*R))[:,None]**1.2; x/=np.abs(x).max()*1.05
w=wave.open("bruto.wav","wb");w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32767).astype("<i2").tobytes());w.close()
g=0
for _ in range(4):
    subprocess.run(["ffmpeg","-v","error","-y","-i","bruto.wav","-af",f"volume={g}dB,alimiter=limit=0.84:attack=2:release=60:level=0,aresample=48000","-t","8","som.wav"],check=True)
    l=float([y for y in subprocess.run(["ffmpeg","-i","som.wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr.split("\n") if " I: " in y][-1].split()[1]); g+=-14-l
print("LUFS",l)
