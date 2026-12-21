#!/usr/bin/env python3
"""Desenho de som da vinheta (só banco do dono em video/sfx). uso: som.py saida.wav"""
import subprocess,sys,os,glob,numpy as np,wave
R=48000;DUR=11.0;B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sfx')
mix=np.zeros((int(R*DUR),2))
def le(n):
    f=glob.glob(f'{B}/*/{glob.escape(n)}*.mp3')[0]
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
def poe(n,batida,db,antes=1.,depois=1.,fi=.02,fo=.3,pan=0):
    """alinha o pico do efeito na batida; recorta com fade nas duas pontas"""
    a=le(n);m=np.abs(a).max(1);k=R//50;e=np.convolve(m**2,np.ones(k)/k,'same');p=int(e.argmax());a=a/m.max()
    i0=max(0,p-int(antes*R));i1=min(len(a),p+int(depois*R));s=a[i0:i1].copy();g=np.ones(len(s))
    f=min(int(fi*R),len(s));g[:f]*=np.sin(np.linspace(0,np.pi/2,f))**2;f=min(int(fo*R),len(s));g[-f:]*=np.cos(np.linspace(0,np.pi/2,f))**2
    s*=g[:,None]*10**(db/20)*np.array([min(1,1-pan),min(1,1+pan)])
    t=int(batida*R)-(p-i0)
    if t<0:s=s[-t:];s[:240]*=np.linspace(0,1,240)[:,None];t=0
    s=s[:len(mix)-t];mix[t:t+len(s)]+=s
poe('Riser Cinematic_by',6.75,-11,antes=6.75,depois=1.25,fi=.5,fo=1.)
poe('Cinematic Impacto4',.12,-5,depois=2.2,fo=1.2)
for t,n,pan in((.95,'Whoosh Fino2',-.3),(1.70,'Whoosh Fino4',.3),(2.40,'Whoosh Fino6',-.2),(3.20,'Whoosh Fino3',.3),(3.95,'Whoosh Fino5',-.3),(4.90,'Whoosh Fino7',.2)):
    poe(n,t,-9,pan=pan);poe('Impacto Grave',t+.03,-13,antes=.1,depois=.6,fo=.45)
poe('Reverb Brilho_by',4.4,-15,depois=1.5,fo=.8)
poe('Whoosh Abafado Grave',6.42,-6,antes=1.,depois=.9)
poe('Impacto Épico',6.95,-3,antes=.5,depois=4.05,fo=2.2)
poe('Hit Orquestra Épico',6.95,-7,antes=.6,depois=4.05,fo=2.2)
poe('Reverb Brilho_by',7.15,-12,depois=3.85,fo=2.)
f=int(.5*R);mix[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]**2
mix/=np.abs(mix).max()*1.12
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((mix*32767).astype('<i2').tobytes());w.close()
