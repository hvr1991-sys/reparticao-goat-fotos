"""Mixa trilha + efeitos (e voz). python som.py -> som-narrado.wav e som-sem-voz.wav (-14 LUFS, pico -1,5)"""
import subprocess,numpy as np,glob,json,re,unicodedata
SR=48000;D=27.5;N=int(SR*D);S='../../sfx/'
def le(f,ss=0,t=None):
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else[])+['-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,'f4').reshape(-1,2).copy()
nf=lambda s:unicodedata.normalize('NFC',s)
arq={nf(p.split('/')[-1]):p for p in glob.glob(S+'**/*.mp3',recursive=True)}
def acha(n): return next(p for k,p in arq.items() if k.startswith(nf(n)+'_by') or k.startswith(nf(n)+'_By') or k==nf(n)+'.mp3')
def fade(x,a,b):
    a,b=min(int(a*SR),len(x)//2),min(int(b*SR),len(x)//2);x[:a]*=np.linspace(0,1,a)[:,None]**1.5;x[-b:]*=np.linspace(1,0,b)[:,None]**2;return x
def poe(buf,x,t):
    i=int(t*SR);j=max(0,-i);i=max(0,i);x=x[j:j+N-i];buf[i:i+len(x)]+=x
def sfx(buf,t,nome,pico,antes=.25,dep=.5):
    x=le(acha(nome));e=np.convolve(np.abs(x).max(1),np.ones(480)/480,'same');k=int(e.argmax())
    a=max(0,k-int(antes*SR));y=x[a:k+int(dep*SR)].copy();y/=np.abs(y).max()+1e-6
    y=fade(y,min(.03 if k-a<4000 else antes*.6,(k-a)/SR+.004),min(dep*.8,.9));poe(buf,y*10**(pico/20),t-(k-a)/SR)
B=lambda k:.28+.466*k
fx=np.zeros((N,2),'f4')
for e in [(.12,'Whoosh Swipe7',-9),(B(1),'Whoosh Fino Curto',-9),(B(1)+.02,'Impacto Curto2',-7,.05,1.1),(B(1)+.4,'Whoosh Swipe9',-15),
 (B(4)-.05,'Transição Digital2_ByEditorPro',-11,.12,.35),(B(4),'Impacto Hit4',-6,.05,1.2),(B(4)+.25,'Whoosh Swipe10',-15),(2.98,'Whoosh Reverso',-8,.5,.25),(3.0,'Digital Camera3',-13,.05,.4),
 (3.2,'Whoosh Swipe13',-14),(B(8),'Whoosh Fino3',-12),(B(9)+.3,'Whoosh Curto',-7,.35,.6),(B(10),'Impacto Hit3',-7,.05,1.0),(5.7,'Whoosh Swipe12',-14),
 (B(13),'Digital Camera5',-9,.05,.5),(6.65,'Tecido Pano7',-13,.1,.3),(7.36,'Impacto Curto',-8,.05,.9),(7.95,'Whoosh Fino6',-8),(8.1,'Zoom Lente Camera9',-14,.1,.3),(8.95,'Tecido Pano4',-13,.2,.4),
 (B(20)-.05,'Transição Digital3_ByEditorPro',-11,.12,.35),(9.7,'Whoosh Swipe5',-10),(B(21),'Impacto Hit5',-9,.05,.9),(11.15,'Whoosh Fino8',-9),
 (11.93,'Transição Grave2_ByEditorPro',-8,.15,.8),(12.42,'Impacto Hit2',-11,.05,.8),(13.0,'Tecido Pano2',-14,.1,.3),(13.85,'Whoosh Fino4',-10),(14.42,'Whoosh Fino9',-10),
 (B(31),'Impacto Hit6',-5,.05,1.1),(15.35,'Whoosh Swipe8',-10),(B(32)+.06,'Passos Madeira',-12,.03,.3),(B(34)-.05,'Digital Camera2',-9,.05,.5),(16.2,'Whoosh Curto R to L',-9,.3,.5),
 (16.85,'Tecido Pano5',-13,.15,.35),(17.45,'Tecido Pano8',-13,.15,.35),(18.0,'Whoosh Swipe6',-14,.2,.3),(19.23,'Cinematic Impacto7',-4,.05,1.4),(20.05,'Whoosh Médio',-9,.4,.6),
 (21.25,'Digital Camera4',-8,.04,.4),(21.6,'Digital Camera6',-10,.04,.4),(B(47),'Impacto Distorcido3',-9,.05,.4),(22.42,'Digital Camera',-10,.04,.4),(B(48)-.02,'Transição Digital_ByEditorPro',-12,.12,.35),
 (23.7,'Riser Ouro Curto',-10,1.6,.12),(23.75,'Cinematic Impacto4',-2,.05,3.2),(23.78,'Impacto Grave',-6,.05,3.2),(24.0,'Whoosh Swipe13',-13)]: sfx(fx,*e)
mus=np.zeros((N,2),'f4');m=le('assets/music/strength-of-the-titans.mp3',30.95,27.5);m=fade(m,.02,1.0);poe(mus,m,0);mus/=np.abs(mus).max()
voz=np.zeros((N,2),'f4');poe(voz,le('assets/voz/narracao.mp3'),.25)
def limpa(x):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','highpass=f=80,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2','-f','f32le','/tmp/v.f32'],input=x.astype('f4').tobytes(),check=True);return np.fromfile('/tmp/v.f32','f4').reshape(-1,2)[:N]
voz=limpa(voz);voz*=.8/np.abs(voz).max()
e=np.abs(voz).max(1);k=int(.18*SR);env=np.convolve(e,np.ones(k)/k,'same');g=np.clip(env/.05,0,1);g=np.convolve(g,np.ones(int(.15*SR))/int(.15*SR),'same')[:,None]
def sai(x,n):
    x=x.astype('f4');cmd=['ffmpeg','-hide_banner','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-']
    f='acompressor=threshold=-14dB:ratio=2.5:attack=5:release=90,alimiter=limit=0.8:level=0'
    r=subprocess.run(cmd+['-af',f+',loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],input=x.tobytes(),capture_output=True).stderr.decode();j=json.loads(r[r.rindex('{'):r.rindex('}')+1])
    gan=-14-float(j['input_i']);subprocess.run(cmd+['-af',f+f',volume={gan}dB,alimiter=limit=0.82:level=0','-c:a','pcm_s16le',n],input=x.tobytes(),capture_output=True,check=True);print(n,j['input_i'],gan)
sai(voz+mus*(.50-.33*g)+fx*(.62-.30*g),'som-narrado.wav');sai(mus*.75+fx*.7,'som-sem-voz.wav')
