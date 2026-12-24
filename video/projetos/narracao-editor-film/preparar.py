import subprocess,re,numpy as np,sys
import pathlib;P=str(pathlib.Path(__file__).resolve().parent.parent/'editor-goat-film')+'/';SR=48000
def rd(f,ss=0): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,'<f4').reshape(-1,2).astype(float)
o=rd('bruto.mp4');N=len(o);mus=np.zeros((N,2));fx=np.zeros((N,2));C={}
h=open(P+'index.html').read()
for t in re.findall(r'<audio[^>]+>',h):
    g=lambda k:re.search(k+r'="([^"]+)"',t).group(1)
    s=g('src');C.setdefault(s,rd(P+s));a=C[s];i=round(float(g('data-start'))*SR);n=min(len(a),N-i,round(float(g('data-duration'))*SR))
    (mus if 'trilha' in s else fx)[i:i+n]+=a[:n]*float(g('data-volume'))
np.savez('st.npz',o=o,mus=mus,fx=fx)

m=(mus+fx).mean(1);x=o.mean(1)
for a in (5,30,60):
    s=slice(a*SR,(a+8)*SR);L=16*SR;c=np.fft.irfft(np.fft.rfft(x[s],L)*np.conj(np.fft.rfft(m[s],L)),L);k=int(c.argmax());lag=k if k<L//2 else k-L;print(a,'lag',lag)
    y=np.roll(m,lag)[s];A=np.stack([np.roll(mus.mean(1),lag)[s],np.roll(fx.mean(1),lag)[s]],1);w=np.linalg.lstsq(A,x[s],rcond=None)[0];r=x[s]-A@w
    print('ganhos',w,'residuo dB',10*np.log10((r**2).mean()/(x[s]**2).mean()))
