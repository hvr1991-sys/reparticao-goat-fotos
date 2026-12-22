"""Mixa voz + trilha + efeitos em assets/mix.wav (−14 LUFS no mp4 final)."""
import subprocess,numpy as np
SR=48000;D=43.5;N=int(SR*D)
def le(f,ss=0,d=None):
    a=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(d)] if d else [])+['-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(a,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
out=np.zeros((N,2),np.float32); fx=np.zeros((N,2),np.float32)
P={'imp1':.68,'imp2':.47,'imp3':.23,'imp4':.06,'imp5':.58,'epico':.58,'w1':.14,'w2':.37,'w4':.59,'w5':.28,'click':.10,'click2':.12,'hud':.11,'riser1':2.8}
B={k:le(f'assets/sfx-limpo/{k}.wav') for k in P}
for k in B: B[k]/=np.abs(B[k]).max()
def toca(k,t,g,al=True,pan=0):
    s=B[k]; i=int((t-(P[k] if al else 0))*SR); j=0
    if i<0: s=s[-i:].copy(); r=min(200,len(s)); s[:r]*=np.linspace(0,1,r)[:,None]; i=0
    n=min(len(s),N-i); e=s[:n].copy()
    if n<len(s): q=min(n,SR//2); e[-q:]*=np.linspace(1,0,q)[:,None]
    fx[i:i+n]+=e*g*np.array([1-max(0,pan),1+min(0,pan)])
# gancho
for k,t,g in[('imp4',.04,.5),('w5',.66,.25),('imp3',1.42,.42),('w2',1.38,.25),('w5',2.44,.25),('imp5',2.86,.55),('imp3',3.2,.3),('w1',4.02,.35)]: toca(k,t,g)
# grade: um clique por minuto (mais leve quanto mais rápido)
for i in range(90): toca('click2' if i%10 else 'click',4.3+4.45*((i+.6)/90)**(1/1.7),.13 if i%10 else .2,pan=(i%10-4.5)/9)
for k,t,g in[('riser1',9.1,.28),('imp1',9.12,.3),('imp3',9.76,.45),('imp2',10.32,.55),('w4',11.75,.32),('imp5',14.27,.35)]: toca(k,t,g)
for k,t,g in[('w2',15,.32),('click',17.2,.3),('imp3',17.2,.25),('w5',17.97,.32),('imp1',19.35,.28),('w1',20.05,.38),('imp4',20.26,.4),('epico',22.14,.6),('w2',23.45,.3)]: toca(k,t,g)
# reta final: relógio + batimento que acelera
def tique(t,g):
    n=int(.05*SR);x=np.arange(n)/SR;s=(np.sin(2*np.pi*2300*x)+.5*np.sin(2*np.pi*3700*x))*np.exp(-x*140)*np.minimum(1,x*3000);i=int(t*SR);fx[i:i+n]+=(s*g)[:,None]
def bate(t,g):
    n=int(.3*SR);x=np.arange(n)/SR;s=np.sin(2*np.pi*(48*x+14*(1-np.exp(-x*18))/18*2))*np.exp(-x*13)*np.minimum(1,x*400);i=int(t*SR);fx[i:i+n]+=(s*g)[:,None]
t=23.75
while t<27.55:
    u=(t-23.75)/3.8; tique(t,.05+.05*u); bate(t,.35+.3*u); bate(t+.16,.2+.2*u); t+=.62-.33*u
for t in np.arange(.1,4,.25): tique(t,.05)
for k,t,g in[('imp5',27.14,.45),('w1',27.72,.4)]: toca(k,t,g)
for i in range(16): toca('click',28.05+i*.083,.24,pan=(i%4-1.5)/4)
for k,t,g in[('imp2',29.42,.5),('hud',31.9,.35),('w2',33.22,.35),('imp3',33.32,.35)]: toca(k,t,g)
for i,t in enumerate((33.95,34.6,35.25,35.9,36.55)): toca(['w5','w2'][i%2],t,.3); toca(['imp3','imp4'][i%2],t+.02,.34)
for k,t,g in[('riser1',37.25,.3),('epico',37.34,.65),('imp5',38.06,.35),('imp2',40.36,.4),('w4',41.15,.25)]: toca(k,t,g)
voz=le('assets/voz/narracao.wav',0,D); voz=np.pad(voz,((0,N-len(voz)),(0,0)))[:N]
mus=le('assets/music/trilha.mp3',52,D)[:N]; mus/=np.sqrt((mus**2).mean())
# trilha: cresce ao longo do vídeo e abaixa sob a voz
tt=np.arange(N)/SR; niv=np.interp(tt,[0,4,11.3,14.9,20,23.6,23.8,27.7,28,33.3,37.3,41,D-1.6,D],[.045,.04,.045,.045,.06,.055,.035,.075,.06,.065,.08,.09,.07,0])
env=np.abs(voz).max(1); k=int(.15*SR); env=np.convolve(env,np.ones(k)/k,'same'); duck=1-.55*np.clip(env/.06,0,1)
fim=np.clip((D-tt)/1.2,0,1)
out=voz*1.0+fx*.55*(1-.3*np.clip(env/.06,0,1))[:,None]*fim[:,None]+mus*(niv*duck)[:,None]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','alimiter=limit=0.89:level=0','-c:a','pcm_s16le','assets/mix.wav'],input=out.astype(np.float32).tobytes(),check=True)
for n,a in(('voz',voz),('fx',fx*.55),('mus',mus*(niv*duck)[:,None])): print(n,'%.1f dBFS rms'%(20*np.log10(np.sqrt((a**2).mean()))), 'pico %.2f'%np.abs(a).max())
