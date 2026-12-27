"""Mixa trilha + efeitos (e voz). python som.py -> som-narrado.wav e som-sem-voz.wav (-14 LUFS, pico -1,5)"""
import subprocess,numpy as np,glob,json,re,unicodedata
SR=48000;D=34.5;N=int(SR*D);S='../../sfx/'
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
(2.92,'Transição Digital2_ByEditorPro',-11,.12,.35),(2.97,'Impacto Hit4',-5,.05,1.2),(3.25,'Whoosh Swipe10',-15),
 (3.86,'Whoosh Reverso',-8,.5,.25),(4.35,'Whoosh Médio',-10,.4,.5),(4.88,'Cinematic Impacto7',-3,.05,1.6),(5.95,'Whoosh Curto R to L',-9,.35,.4),(6.0,'Digital Camera3',-13,.05,.4),
 (6.2,'Whoosh Swipe13',-14),(7.0,'Whoosh Fino3',-12),(7.95,'Whoosh Curto',-7,.35,.6),(8.12,'Impacto Hit3',-7,.05,1.0),(8.87,'Whoosh Swipe12',-14),
 (9.52,'Digital Camera5',-9,.05,.5),(9.85,'Tecido Pano7',-13,.1,.3),(10.56,'Impacto Curto',-8,.05,.9),(11.8,'Whoosh Fino6',-8),(12.0,'Zoom Lente Camera9',-14,.1,.3),(12.75,'Tecido Pano4',-13,.2,.3),
 (13.05,'Transição Digital3_ByEditorPro',-11,.12,.35),(13.2,'Whoosh Swipe5',-10),(13.77,'Impacto Hit5',-9,.05,.9),(15.35,'Whoosh Fino8',-9),
 (16.1,'Transição Grave2_ByEditorPro',-8,.15,.8),(16.8,'Tecido Pano2',-14,.1,.3),(17.5,'Impacto Hit2',-10,.05,.7),(18.05,'Whoosh Fino4',-10),(18.3,'Impacto Hit6',-5,.05,1.1),
 (18.95,'Whoosh Swipe8',-10),(19.07,'Passos Madeira',-12,.03,.3),(20.2,'Digital Camera2',-9,.05,.5),(20.42,'Tecido Pano5',-13,.1,.3),(20.85,'Tecido Pano8',-13,.15,.3),(21.3,'Whoosh Swipe6',-14,.2,.3),
 (22.2,'Impacto Distorcido3',-5,.05,.7),(23.9,'Whoosh Fino9',-10),(24.6,'Digital Camera4',-9,.04,.4),(24.95,'Impacto Curto2',-7,.05,.8),(25.64,'Digital Camera6',-10,.04,.4),
 (26.12,'Transição Digital_ByEditorPro',-12,.12,.35),(26.25,'Impacto Hit4',-6,.05,.8),(26.9,'Impacto Hit6',-5,.05,.9),(27.4,'Digital Camera',-10,.04,.4),(27.82,'Digital Camera4',-10,.04,.4),(28.18,'Impacto Hit3',-7,.05,1.0),
 (29.15,'Whoosh Swipe9',-11),(29.58,'Impacto Hit5',-6,.05,.9),(30.6,'Riser Ouro Curto',-10,1.4,.12),(30.65,'Cinematic Impacto4',-2,.05,3.4),(30.68,'Impacto Grave',-6,.05,3.4),(30.95,'Whoosh Swipe13',-13)]: sfx(fx,*e)
mus=np.zeros((N,2),'f4');m=le('assets/music/strength-of-the-titans.mp3',24.05,34.5);m=fade(m,.02,1.6);poe(mus,m,0);mus/=np.abs(mus).max()
voz=np.zeros((N,2),'f4');poe(voz,le('assets/voz/narracao-v2.mp3'),.25)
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
