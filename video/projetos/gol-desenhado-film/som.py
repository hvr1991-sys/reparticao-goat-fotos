"""Som do gol desenhado: torcida, chutes, lápis e batidas das estrelas. python3 som.py saida.wav"""
import sys, subprocess, os, numpy as np, re
SR=48000; AQ=os.path.dirname(os.path.abspath(__file__)); SFX=AQ+'/../../sfx/'
src=open(AQ+'/filme.py').read(); ns={}
exec(src[src.index('R=[(1,n)'):src.index('def trave')],ns); R,MINI,INI4,INI5=ns['R'],ns['MINI'],ns['INI4'],ns['INI5']
DUR=len(R)/12; N=int(DUR*SR)
def t(a,n): return min((abs(m-n),k) for k,(b,m) in enumerate(R) if b==a)[1]/12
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
tg=[t(1,92),t(2,292),t(3,412)]; t4,t5=INI4/12,INI5/12
# torcida: baixa no começo, explode em cada gol e some quando entram as estrelas
b=le('Grito Publico',14,DUR+1,.25,.5,'highpass=f=70,lowpass=f=7500'); b/=np.sqrt((b**2).mean()); u=np.arange(len(b))/SR
env=np.interp(u,[0,t(1,36),t(1,72),tg[0]-.1,tg[0]+.25,t(2,168)-.1,t(2,190),t(2,228),t(2,232)+.1,tg[1]-.2,tg[1]+.3,t(3,326),t(3,356),t(3,362)+.1,tg[2],tg[2]+.4,t(3,440),t4,t4+.9,t5+.3,t5+1.2,DUR-1.6,DUR],
 [.055,.07,.11,.16,.33,.24,.12,.10,.17,.2,.33,.2,.15,.22,.25,.31,.2,.13,.03,.03,.15,.13,0]); poe(b*env[:,None],0,1)
g=le('Gritos Comemorando2',0,5,.15,1.2,'highpass=f=120'); poe(pico(g),tg[0]-.15,.22); 
g=le('Grito Homens',0,3.2,.12,1.1,'highpass=f=150'); poe(pico(g),tg[1]-.1,.16)
# chutes
poe(chute(150),t(1,34),.55,.35); poe(chute(165,.2,.8),t(1,72),.95); poe(chute(150),t(2,174),.6,.2); poe(chute(170,.22,.9),t(2,230),1.0); poe(chute(165,.2,.8),t(3,360),.95,.1)
for s,g_ in ((t(1,92),.30),(t(2,296),.38),(t(3,414),.36)):      # bola na rede
    r=np.random.default_rng(3); n=int(.35*SR); a=r.normal(0,1,(n,2))*np.exp(-np.arange(n)/SR*13)[:,None]; a=np.stack([np.convolve(a[:,c],np.ones(9)/9,'same') for c in (0,1)],1); poe(fade(pico(a).astype(np.float32),.01,.08),s,g_)
# lápis: chão contínuo bem baixo e forte quando escreve
l=le('Lápis Rabiscando',0,None,.05,.3); 
k=np.concatenate([l]*4)[:N]; poe(fade(pico(k),.1,.4),0,.085)
d=le('Lápis Desenho',1,.55,.02,.12); d2=le('Lápis Desenho',4,.7,.02,.15)
for s,a in ((t(1,92),d),(t(2,204),d2),(t(2,290),d2),(t(3,436),d)): poe(pico(a),s,.42)
# câmera varrendo
w=pico(le('Whoosh Fino4',0,None,.02,.2)); p=np.abs(w).max(1).argmax()/SR
poe(w,t(2,260)-p,.26); poe(w,t(3,334)-p,.2); poe(w,t(2,186)-p,.13)
# minicenas e estrelas
h=[pico(le(n,0,2.2,.0,1.5)) for n in ('Impacto Hit5','Impacto Curto2','Impacto Hit3')]; h=[x[max(0,int(np.argmax(np.abs(x).max(1)>.25))-200):] for x in h]; h=[fade(x.copy(),.002,.8) for x in h]
ac=0
for i,m in enumerate(MINI):
    tot=m-3; poe(chute(175+8*i,.14,.7),t4+(ac+tot*.55)/12,.5); poe(h[[0,1,0,1,1][i]],t4+(ac+m-3)/12,[.5,.5,.55,.55,.8][i]); poe(chute(120,.25,.2),t4+(ac+m-3)/12,.6); ac+=m
v=le('Violoncelo Dó Maior Suave',0,DUR-t4+.2,.9,2.0); poe(pico(v),t4-.2,.2)
poe(pico(le('Lápis Desenho',2,1.3,.03,.3)),t5,.5); poe(pico(le('Reverb Brilho',0,DUR-t5-.35,.02,1.6)),t5+.35,.3)
X=fade(X[:N].copy(),.02,.6)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_f32le',sys.argv[1]],input=X.tobytes()); print('ok',DUR,'gols',tg,'estrelas',t4,t5)
