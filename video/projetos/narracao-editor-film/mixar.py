import numpy as np,subprocess
SR=48000;z=np.load('st.npz');o,mus,fx=z['o'],z['mus'],z['fx'];N=len(o)
mus=np.roll(mus,192,0);fx=np.roll(fx,192,0)
subprocess.run('ffmpeg -v error -y -i voz.mp3 -ac 1 -ar 48000 -af highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5 -c:a pcm_f32le -f f32le vc.raw',shell=True,check=True)
v=np.fromfile('vc.raw','<f4').astype(float)
B=[(0,3.55,.1),(3.88,6.40,4.35),(6.60,7.68,7.0),(7.93,9.17,10.0),(9.18,10.22,11.6),(10.34,12.74,12.68),(12.97,20.14,15.1),(20.34,22.06,22.35),(22.35,24.17,24.25),(24.28,25.50,26.3),(25.54,26.24,28.85),(26.33,27.66,30.4),(27.90,29.50,34.2),(29.79,34.58,36.6),(34.81,38.53,42.0),(38.79,42.48,46.2),(42.66,44.52,51.2),(44.82,46.96,54.2),(47.08,48.64,56.4),(48.83,50.24,58.05),(50.44,53.47,60.0),(53.63,55.61,63.1),(55.83,57.42,66.0),(57.63,58.41,68.8),(58.62,59.38,70.35),(59.55,60.72,71.85),(60.99,62.25,74.2)]
voz=np.zeros(N);duck=np.zeros(N);fim=0
for a,b,t in B:
    s=v[int(a*SR):int(b*SR)].copy();f=int(.012*SR);s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f)
    assert t>=fim-.001,(a,t,fim); i=int(t*SR);voz[i:i+len(s)]+=s
    if t-fim<1.0: duck[int(fim*SR):i]=1
    duck[i:i+len(s)]=1;fim=t+b-a
# rampa suave: desce ~0,2s antes, volta em ~0,4s
k=int(.4*SR);w=np.hanning(k);w/=w.sum()
L=1<<22;c=np.fft.irfft(np.fft.rfft(np.pad(duck,(k,k),mode='edge'),L)*np.fft.rfft(w,L),L);d=np.clip(c[k+k//2:k+k//2+N],0,1)[:,None]
rms=lambda x:np.sqrt((x**2).mean())
g=10**(-15.5/20)/rms(voz[np.abs(voz)>10**(-35/20)]);voz*=g*.8
bed=(1-d)*o+d*(mus*1.63*10**(-15/20)+fx*1.2*10**(-3/20))
print('voz x cama (dB)',20*np.log10(rms(voz[duck>0])/rms(bed.mean(1)[duck>0])))
m=bed+voz[:,None];m.astype('<f4').tofile('m.raw');voz.astype('<f4').tofile('sovoz.raw');print('fim',fim)
