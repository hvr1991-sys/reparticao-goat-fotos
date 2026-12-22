"""Mixagem: voz + trilha + efeitos -> assets/audio/mix.wav (-14 LUFS)."""
import subprocess,numpy as np,json,os,re
SR=48000;D=33.6;N=int(SR*D);B="../../sfx/"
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
H="SFX Hits PRO/%s_byEditorPro.mp3";W="SFX Whoosh PRO/%s_byEditorPro.mp3";I="SFX Interface PRO/%s_byEditorPro.mp3"
L=[("hit-40",H%"Cinematic Impacto5",.28,.5,.05,2),("sobe1",W%"Whoosh Fino4",.4,.2,.2,.7),
("parou",H%"Impacto Curto2",3.34,.42,.08,1.2),("chicote",W%"Whoosh Swipe13",3.78,.34,.3,.65),("foto2",W%"Whoosh Swipe10",4.3,.3,.2,.6),("foto3",W%"Whoosh Swipe7",5.12,.3,.25,.7),("acelerou",H%"Impacto Hit3",5.26,.5,.08,1.8),
("portas",W%"Whoosh Metal Curto",5.94,.34,.3,1),("odometro",I%"UI_Interface2",6.5,.16,.3,.8),("hit-41",H%"Impacto Hit5",8.28,.52,.15,1.7),("gols1",W%"Whoosh Fino7",8.85,.2,.15,.5),
("cubo",W%"Whoosh Médio",9.5,.36,.35,1),("hit-34",H%"Impacto Hit6",11.64,.52,.2,1.7),("fita1",W%"Whoosh Swipe5",12.36,.24,.15,.5),("fita2",W%"Whoosh Swipe8",13.18,.24,.15,.55),
("persianas",W%"Whoosh Reverso",14.02,.3,.4,.8),("barra1",W%"Whoosh Fino5",14.35,.2,.15,.5),("barra2",W%"Whoosh Fino6",14.65,.2,.15,.5),("linha",W%"Whoosh Fino Curto",15.65,.22,.2,.6),("d40",H%"Impacto Curto",17.3,.3,.2,1.2),
("cunha",W%"Whoosh Tec Curto",17.88,.32,.3,.9),("carta1",W%"Whoosh Fino8",18.12,.2,.12,.4),("carta2",W%"Whoosh Fino9",18.47,.2,.12,.4),("batida75",H%"Cinematic Impacto7",19.76,.58,.12,2),("sobe6",W%"Whoosh Curto R to L",20.0,.2,.15,.6),
("glitch","SFX Reverb PRO/Reverb Glitchado Curto_byEditorPro.mp3",21.12,.26,.12,.5),("ofim",H%"Impacto Grave",22.02,.4,.05,1.1),("fatia",W%"Whoosh Swipe6",22.3,.36,.12,.6),
("mergulho",W%"Whoosh Vibrante ",22.8,.34,.35,.9),("muro",W%"Whoosh_Abafado",23.3,.2,.4,1.2),("hit-991",H%"Hit Orquestra Épico",24.68,.45,.12,1.9),
("mosaico",W%"Whoosh Mágico",25.76,.26,.35,.9),("enche",W%"Whoosh Gelo",26.8,.22,.6,1),("circulo",W%"Whoosh Swipe11",27.45,.3,.2,.6),("nove",H%"Impacto Distorcido",27.98,.5,.12,1.4),
("rolo",W%"Whoosh Swipe3",28.74,.3,.3,1.2),("passa",W%"Whoosh Fogo",29.75,.28,.35,.8),("cam1",I%"Shutter Câmera2",29.92,.3,.03,.3),("cam2",I%"Shutter Câmera5",30.0,.3,.03,.3),("cam3",I%"Shutter Câmera7",30.09,.3,.03,.3),
("hit-cris",H%"Impacto Épico",30.26,.58,.2,2.6),("fica",H%"Cinematic Impacto6",30.64,.5,.05,2.9)]
import glob,unicodedata as ud
_n=lambda x:re.sub("[^a-z0-9]","",ud.normalize("NFD",x.lower()).encode("ascii","ignore").decode()).replace("byeditorpro","")
def acha(p):
    d,f=os.path.split(p);c=[x for x in os.listdir(B+d) if _n(x)==_n(f)];assert c,p;return d+"/"+c[0]
L=[(a,acha(b),*r) for a,b,*r in L]
for x in L: sfx(*x)
# tique do contador: um por fileira, leve
t=le(B+"motionsmith/ui/"+sorted(f for f in os.listdir(B+"motionsmith/ui") if f.startswith("click"))[0]) if any(f.startswith("click") for f in os.listdir(B+"motionsmith/ui")) else None
if t is not None:
    t=t[:int(.12*SR)];t/=np.abs(t).max()+1e-6;t[-1500:]*=np.linspace(1,0,1500)[:,None]
    # régua de idades, contadores e bolas: tique leve
    for x in (1.44,1.52,1.61,1.71,1.82,1.95,2.1,2.29,2.55,3.0): poe(t,x,.13)
    for i in range(6): poe(t,8.18+i*.055,.08)
    for i in range(10): poe(t,25.95+i*.09,.08)
    for i in range(9): poe(t,28.04+i*.045,.14)
# trilha: abafada até "acelerou", abre junto com a palavra; abaixa sob a voz
mu=le("assets/music/trilha.mp3",30,D+1)
def batida(a):
    m=np.abs(np.diff(np.sqrt(np.add.reduceat((a[:SR*8]**2).mean(1),np.arange(0,SR*8,480)))));per=60/122.5*100
    s=[m[(np.arange(0,15)*per+o).astype(int)].sum() for o in range(int(per))];return int(np.argmax(s))/100
b=batida(mu);per=60/122.5;desl=(5.23-b)%per;mu=mu[int((per-desl)*SR)%int(per*SR):]
grava("/tmp/mu.wav",mu[:N]);lp=le_=None
subprocess.run(["ffmpeg","-v","error","-y","-i","/tmp/mu.wav","-af","lowpass=f=380,lowpass=f=380","/tmp/mulp.wav"],check=True);lp=le("/tmp/mulp.wav")[:N];mu=mu[:N]
T=np.arange(N)/SR;ab=np.clip((T-5.13)/.1,0,1)[:len(mu),None];mu=mu*ab+lp[:len(mu)]*1.3*(1-ab)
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
