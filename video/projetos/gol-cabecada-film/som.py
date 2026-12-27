"""Som da cabeçada desenhada: torcida, passes, cabeçadas, lápis e batidas das estrelas. python3 som.py saida.wav"""
import sys, subprocess, os, numpy as np, re
SR=48000; AQ=os.path.dirname(os.path.abspath(__file__)); SFX=AQ+'/../../sfx/'
src=open(AQ+'/filme.py').read(); ns={}
exec(src[src.index('N1,N2'):src.index('def at(')],ns); R,INI5,INI6,S1,S2,S3,S5=[ns[k] for k in ('R','INI5','INI6','S1','S2','S3','S5')]
DUR=len(R)/12; N=int(DUR*SR)
def t(c,j): return [k for k,(b,_) in enumerate(R) if b==c][0]/12+j/12
def le(nome,ini=0,dur=None,fi=.01,fo=.15,af=None):
    f=[os.path.join(r,x) for r,_,fs in os.walk(SFX) for x in fs if re.match(re.escape(nome)+r'_[bB]y',x)][0]
    c=['ffmpeg','-v','error','-ss',str(ini)]+(['-t',str(dur)] if dur else [])+['-i',f]+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-']
    a=np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).reshape(-1,2).copy(); return fade(a,fi,fo)
def fade(a,fi,fo):
    n=min(len(a),int(fi*SR)); a[:n]*=np.linspace(0,1,n)[:,None]**1.5; n=min(len(a),int(fo*SR)); a[len(a)-n:]*=np.linspace(1,0,n)[:,None]**1.5; return a
def pico(a): return a/(np.abs(a).max()+1e-9)
X=np.zeros((N+SR*12,2),np.float32)
def poe(a,s,g,pan=0):
    i=int(max(0,s)*SR); X[i:i+len(a)]+=a[:len(X)-i]*g*np.array([1-max(0,pan),1+min(0,pan)],np.float32)
def chute(f=150,d=.16,cl=.5):
    n=int(d*SR); u=np.arange(n)/SR; r=np.random.default_rng(int(f)); fr=f*np.exp(-u*13)+52
    a=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-u*26); k=r.normal(0,1,n)*np.exp(-u*230)*cl; k=np.convolve(k,np.ones(5)/5,'same')
    a=(a+k)*np.minimum(1,u/.0012); return fade(np.stack([a,a],1).astype(np.float32),.0005,.03)

c1,g1,c2,g2,c3=t(1,S1['cabeca']),t(1,S1['gol']),t(2,S2['cabeca']),t(2,S2['gol']),t(3,S3['cabeca']); t3,t4,t5,t6=t(3,0),t(4,0),INI5/12,INI6/12
# torcida: baixa na jogada, cresce no cruzamento, explode no gol, prende a respiração no salto
b=le('Grito Publico',14,min(DUR+1,40),.25,.5,'highpass=f=70,lowpass=f=7500'); b/=np.sqrt((b**2).mean()); u=np.arange(len(b))/SR
env=np.interp(u,[0,t(1,S1['cruza']),c1,g1-.1,g1+.25,t(2,0)-.1,t(2,8),c2-.3,c2+.1,g2-.1,g2+.3,t3-.1,t3+.2,c3,c3+.4,t4,t4+1.6,t5,t5+S5['salto']/12,t5+S5['pouso']/12-.08,t5+S5['pouso']/12+.12,t5+S5['estrelas']/12,t6+.3,t6+1.2,DUR-1.6,DUR],
 [.06,.10,.17,.2,.34,.24,.12,.08,.16,.2,.34,.24,.13,.16,.26,.24,.3,.22,.2,.13,.40,.26,.05,.15,.13,0]); poe(b*env[:,None],0,1)
g=le('Gritos Comemorando2',0,5,.15,1.2,'highpass=f=120'); poe(pico(g),g1-.15,.22)
g=le('Grito Homens',0,3.2,.12,1.1,'highpass=f=150'); poe(pico(g),g2-.1,.17)
# passes, toques na corrida, cruzamento e cabeçadas (mais secas e agudas que o chute)
poe(chute(150),t(1,S1['passe']),.45,-.3); poe(chute(155),t(1,8),.45); poe(chute(150),t(1,S1['devolve']),.5,-.2); poe(chute(140),t(1,24),.25,-.2); poe(chute(140),t(1,30),.25,-.2)
poe(chute(168,.2,.8),t(1,S1['cruza']),.9,-.25)
for s,g_ in ((c1,.85),(c2,1.0),(c3,.9)): poe(chute(235,.13,.55),s,g_,.15); poe(chute(120,.16,.1),s,g_*.35)
for s,g_ in ((g1,.30),(g2,.38)):
    r=np.random.default_rng(3); n=int(.35*SR); a=r.normal(0,1,(n,2))*np.exp(-np.arange(n)/SR*13)[:,None]; a=np.stack([np.convolve(a[:,c],np.ones(9)/9,'same') for c in (0,1)],1); poe(fade(pico(a).astype(np.float32),.01,.08),s,g_,-.3)
l=le('Lápis Rabiscando',0,None,.05,.3); k=np.concatenate([l]*(1+N//len(l)))[:N]; poe(fade(pico(k),.1,.4),0,.085)
d=le('Lápis Desenho',1,.55,.02,.12); d2=le('Lápis Desenho',4,.7,.02,.15)
for s,a in ((g1,d),(t(2,S2['salto']+1),d2),(g2,d2),(t(4,17),d),(t(4,22),d2)): poe(pico(a),s,.42)
# câmera varrendo, impulso do salto e bola voltando para o ângulo
w=pico(le('Whoosh Fino4',0,None,.02,.2)); p=np.abs(w).max(1).argmax()/SR
poe(w,t(1,44)-p,.26); poe(w,t(2,S2['salto']+3)-p,.16); poe(w,c2+.42-p,.26); poe(w,t(3,3)-p,.13); poe(w,c3+.4-p,.2)
h=[pico(le(n,0,2.2,.0,1.5)) for n in ('Impacto Hit5','Impacto Curto2','Impacto Hit3')]; h=[x[max(0,int(np.argmax(np.abs(x).max(1)>.25))-200):] for x in h]; h=[fade(x.copy(),.002,.8) for x in h]
poe(h[1],t(4,16),.35); 
# SIIU: passadas, impulso, giro, pouso com a torcida gritando junto, estrelas saindo do corpo
siu,ps,es,vo=[t5+S5[k]/12 for k in ('salto','pouso','estrelas','voa')]
for k in range(5): poe(chute(105,.13,.35),t5+.12+k*.3,.32,-.3+k*.07)
poe(chute(125,.18,.3),siu,.6); poe(w,siu+.12-p,.24); w2=pico(le('Whoosh Fino4',0,None,.02,.2,'asetrate=44100*.8,aresample=48000')); p2=np.abs(w2).max(1).argmax()/SR; poe(w2,siu+.62-p2,.24)
poe(h[0],ps,.8); poe(chute(95,.3,.4),ps,.9)
g=le('Grito Homens',0,3.2,.03,1.4,'highpass=f=150'); poe(pico(g),ps-.05,.34); g=le('Gritos Comemorando',0,3.4,.05,1.6,'highpass=f=120'); poe(pico(g),ps,.24); poe(pico(d2),ps+.05,.35)
for i in range(5): poe(chute(235+8*i,.12,.5),es+i*.8/12,.4)
poe(w,vo+.2-p,.3); poe(h[1],t6-.08,.45)
v=le('Violoncelo Dó Maior Suave',0,DUR-vo+.2,.6,2.0); poe(pico(v),vo-.2,.2)
poe(pico(le('Lápis Desenho',2,1.3,.03,.3)),t6,.5); poe(pico(le('Reverb Brilho',0,DUR-t6-.35,.02,1.6)),t6+.35,.3)
X=fade(X[:N].copy(),.02,.6)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_f32le',sys.argv[1]],input=X.tobytes()); print('ok',DUR)
