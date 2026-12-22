"""Mixagem: voz + trilha + efeitos -> assets/audio/mix.wav (-14 LUFS)."""
import subprocess,numpy as np,json,os,re
SR=48000;D=34.0;N=int(SR*D);B="../../sfx/"
def le(f,ss=0,t=None):
    c=["ffmpeg","-v","error","-ss",str(ss)]+(["-t",str(t)] if t else [])+["-i",f,"-ac","2","-ar",str(SR),"-f","f32le","-"]
    return np.frombuffer(subprocess.check_output(c),np.float32).reshape(-1,2).copy()
def grava(f,a):
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le",f],input=a.astype(np.float32).tobytes(),check=True)
mix=np.zeros((N,2),np.float32)
def poe(a,t,g=1):
    i=int(t*SR);
    if i<0:a=a[-i:];i=0
    a=a[:N-i];mix[i:i+len(a)]+=a*g
pk={}
def sfx(nome,arq,alvo,g,antes,dur):
    """alvo = instante do pico; antes = quanto do som entra antes do pico; dur = total. Fade nas pontas, nunca corte seco."""
    f=B+arq;a=le(f);e=np.convolve((a**2).mean(1),np.ones(960)/960,"same");p=int(e.argmax());i=max(0,p-int(antes*SR));c=a[i:i+int(dur*SR)].copy()
    n1=int(.02*SR);n2=int(min(.6,dur*.45)*SR);c[:n1]*=np.linspace(0,1,n1)[:,None];c[-n2:]*=(np.linspace(1,0,n2)**2)[:,None]
    c/=np.abs(c).max()+1e-6;grava(f"assets/sfx-limpo/{nome}.wav",c);poe(c,alvo-(p-i)/SR,g)
H="SFX Hits PRO/%s_byEditorPro.mp3";W="SFX Whoosh PRO/%s_byEditorPro.mp3"
L=[("hit-40",H%"Impacto Hit2",.28,.5,.05,2),("sobe-chao",W%"Whoosh Curto2",.42,.22,.25,1),
("vira-cinza",W%"Whoosh Abafado Grave",2.9,.22,.7,1.7),("corre",W%"Whoosh Swipe2",3.98,.35,.4,1.2),("acelerou",H%"Impacto Distorcido2",5.05,.5,.15,1.8),
("faixas1",W%"Whoosh Trovao",6.15,.35,.25,1.5),("selo25",W%"Whoosh Fino2",6.6,.2,.15,.6),("hit-41",H%"Impacto Hit4",9.38,.5,.2,1.9),
("chicote",W%"Whoosh Curto",10.66,.35,.28,.7),("selo26",W%"Whoosh Swipe4",11.25,.18,.2,.6),("hit-34",H%"Impacto Curto",13.05,.5,.25,1.7),("contando",W%"Whoosh Mágico2",14.38,.2,.15,.7),
("iris",W%"Whoosh Vibrante ",15.33,.28,.45,.75),("barra1",W%"Whoosh Swipe5",15.62,.2,.2,.45),("barra2",W%"Whoosh Swipe8",15.92,.2,.22,.5),("linha30",H%"Impacto Distorcido3",17.12,.32,.05,1.2),
("sobe75",W%"Whoosh Swipe3",18.1,.3,.35,1.3),("oFim",H%"Cinematic Impacto4",21.22,.4,.15,1.2),("risco",W%"Whoosh Swipe6",21.5,.32,.12,.65),
("mergulho",W%"Whoosh Fogo",21.9,.32,.25,1),("hit-991",H%"Cinematic Impacto3",23.3,.55,.07,2.1),
("faixas2",W%"Whoosh Reverso",24.7,.35,.4,.85),("nove",H%"Impacto Distorcido",25.45,.36,.1,1.3),("mil",H%"Cinematic Impacto2",27.33,.42,.14,1.6),
("idade",W%"Whoosh Gelo",29.3,.25,.22,.42),("hit-cris",H%"Impacto Épico",29.94,.55,.35,2.5),("fica",H%"Impacto Grave",30.5,.5,.05,3.2)]
for x in L: sfx(*x)
# tique do contador: um por fileira, leve
t=le(B+"motionsmith/ui/"+sorted(f for f in os.listdir(B+"motionsmith/ui") if f.startswith("click"))[0]) if any(f.startswith("click") for f in os.listdir(B+"motionsmith/ui")) else None
if t is not None:
    t=t[:int(.12*SR)];t/=np.abs(t).max()+1e-6;t[-1500:]*=np.linspace(1,0,1500)[:,None]
    for i in range(0,75,5): poe(t,18.34+i*.0115,.1)
    for i in range(5): poe(t,1.5+i*.17,.14)
    for i in range(9): poe(t,26.72+i*.055,.14)
# trilha: abafada até "acelerou", abre junto com a palavra; abaixa sob a voz
mu=le("assets/music/trilha.mp3",30,D+1)
def batida(a):
    m=np.abs(np.diff(np.sqrt(np.add.reduceat((a[:SR*8]**2).mean(1),np.arange(0,SR*8,480)))));per=60/122.5*100
    s=[m[(np.arange(0,15)*per+o).astype(int)].sum() for o in range(int(per))];return int(np.argmax(s))/100
b=batida(mu);per=60/122.5;desl=(5.05-b)%per;mu=mu[int((per-desl)*SR)%int(per*SR):]
grava("/tmp/mu.wav",mu[:N]);lp=le_=None
subprocess.run(["ffmpeg","-v","error","-y","-i","/tmp/mu.wav","-af","lowpass=f=380,lowpass=f=380","/tmp/mulp.wav"],check=True);lp=le("/tmp/mulp.wav")[:N];mu=mu[:N]
T=np.arange(N)/SR;ab=np.clip((T-4.95)/.1,0,1)[:len(mu),None];mu=mu*ab+lp[:len(mu)]*1.3*(1-ab)
voz=le("assets/audio/narracao.wav")
env=np.zeros(N)
for a,z in json.load(open("dados/falas.json")): env=np.maximum(env,np.clip(np.minimum((T-a+.15)/.15,(z+.25-T)/.25),0,1))
gm=.34*(1-env)+.15*env; gm*=np.clip(T/.15,0,1)*np.clip((D-T)/1.6,0,1)
mix[:len(mu)]+=mu*gm[:len(mu),None]
poe(voz,0,1.25)
grava("/tmp/pre.wav",mix)
r=subprocess.run(["ffmpeg","-i","/tmp/pre.wav","-af","alimiter=limit=0.7:level=false,loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
m=json.loads(r[r.rindex("{"):])
g=-14.3-float(m["input_i"])
subprocess.run(["ffmpeg","-v","error","-y","-i","/tmp/pre.wav","-af",f"alimiter=limit=0.7:level=false,volume={g}dB,alimiter=limit=0.86:level=false","-ar","48000","assets/audio/mix.wav"],check=True)
print(subprocess.run(["ffmpeg","-i","assets/audio/mix.wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr[-420:])
