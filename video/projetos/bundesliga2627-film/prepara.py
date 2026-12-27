"""Recortes -> camadas em duotone (preto, creme, amarelo GOAT). Entrada: pasta com foto/ e cut/."""
import sys,numpy as np,cv2
D=sys.argv[1];O='assets/img/'
def rd(p): return cv2.imread(f'{D}/{p}',cv2.IMREAD_UNCHANGED)
def duo(im,stops,lo=2,hi=98,gam=1.,clahe=2.):
  g=cv2.cvtColor(im[:,:,:3],cv2.COLOR_BGR2GRAY); g=cv2.createCLAHE(clahe,(6,6)).apply(g).astype(np.float32)
  m=im[:,:,3]>40 if im.shape[2]==4 else np.ones(g.shape,bool)
  a,b=np.percentile(g[m],[lo,hi]); g=np.clip((g-a)/(b-a),0,1)**gam
  xs=[s[0] for s in stops]; out=np.zeros(im.shape[:2]+(4,),np.uint8)
  for c in range(3):
    out[:,:,2-c]=np.interp(g,xs,[int(s[1][1+2*c:3+2*c],16) for s in stops])
  out[:,:,3]=im[:,:,3] if im.shape[2]==4 else 255
  return out
def trim(im):
  ys,xs=np.where(im[:,:,3]>20); return im[ys.min():ys.max()+1,xs.min():xs.max()+1]
def aperta(im,e=1):
  a=cv2.erode(im[:,:,3],np.ones((3,3),np.uint8),iterations=e); im=im.copy(); im[:,:,3]=cv2.GaussianBlur(a,(3,3),0); return im
def sv(n,im,q=88): cv2.imwrite(O+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q]); print(n,im.shape)
PB=[(0,'#0b0b0f'),(.3,'#2b2d36'),(.62,'#8b8f98'),(1,'#f6efd9')]
AM=[(0,'#17120a'),(.28,'#6b4c05'),(.6,'#FFC40f'),(.85,'#FFD318'),(1,'#fff0b0')]
if __name__=='__main__':
  g=aperta(rd('cut/gate2.png')); g=trim(g); h=g.shape[0]; g=g[:int(h*.97)]; sv('portao',duo(g,PB,clahe=3))
  e=aperta(trim(rd('cut/eagle2.png')),2); e=duo(e,PB,gam=.8,clahe=3); sv('aguia',e)
  sv('kombi',duo(aperta(trim(rd('cut/van3.png'))),[(0,'#0b0b0f'),(.35,'#6d6347'),(.7,'#e9dcae'),(1,'#fbf4dc')]))
  av=trim(rd('cut/aviao1.png')); sv('aviao',duo(aperta(av),[(0,'#1a0505'),(.45,'#b3170f'),(.8,'#E8291c'),(1,'#f8d9bf')]))
  c=rd('foto/ceu2.jpg')[0:800]; c=cv2.resize(c,(2200,2600),interpolation=cv2.INTER_CUBIC); sv('ceu',duo(c,[(0,'#9fbccb'),(.35,'#c3d5d6'),(.6,'#efe8cd'),(1,'#fbf5de')],clahe=1.2)[:,:,:3],85)
  def faixa(src,box,w,n,st,seed,amp=26,gam=1.):
    x0,y0,x1,y1=box; f=rd(src)[y0:y1,x0:x1]; k=w/f.shape[1]; f=cv2.resize(f,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    f=cv2.addWeighted(f,1.6,cv2.GaussianBlur(f,(0,0),3),-.6,0); o=duo(f,st,gam=gam)
    r=np.random.default_rng(seed); H,W=o.shape[:2]; top=np.full(W,0.)
    # topo recortado em volta de cabecas (arcos)
    x=-20; al=np.zeros((H,W),np.uint8); al[amp*3:]=255
    while x<W+40:
      R=int(r.integers(int(amp*.7),int(amp*1.25))); cy=amp*3+int(r.integers(-amp,amp//2)); cv2.ellipse(al,(x,cy),(R,int(R*1.25)),0,0,360,255,-1); cv2.rectangle(al,(x-int(R*1.5),cy+R),(x+int(R*1.5),H),255,-1); x+=int(R*2.1)
    o[:,:,3]=cv2.GaussianBlur(al,(3,3),0); sv(n,o)
  faixa('foto/crowd2.jpg',(20,230,1000,560),2200,'torc1',AM,1,20)
  faixa('foto/crowd2.jpg',(180,330,860,700),2200,'torc2',AM,2,34)
  # arvore desfocada, papel, reticula e grao
  r=np.random.default_rng(5); H,W=1300,800; m=np.zeros((H,W),np.float32)
  for _ in range(420):
    y=r.uniform(60,H-60); w=90+190*np.sin(np.pi*min(1,y/900))**.7; cv2.circle(m,(int(W/2+r.normal(0,w*.62)),int(y)),int(r.uniform(16,46)),float(r.uniform(.55,1)),-1)
  cv2.rectangle(m,(370,500),(430,H),1.,-1); m=cv2.GaussianBlur(m,(0,0),15); t=np.zeros((H,W,4),np.uint8); k=cv2.GaussianBlur(r.random((H,W)).astype(np.float32),(0,0),16); k=(k-k.min())/(k.max()-k.min())
  for c,(a,b) in enumerate([(24,74),(18,62),(16,58)]): t[:,:,c]=a+(b-a)*k
  t[:,:,3]=np.clip(m*1.25,0,1)*255; sv('arvore',t)
  n=cv2.GaussianBlur(r.random((1200,1000)).astype(np.float32),(0,0),40); n=(n-n.min())/(n.max()-n.min()); f=r.random((1200,1000)); g=222+18*n+8*f; sv('papel',np.dstack([g*.84,g*.955,g]).clip(0,255).astype(np.uint8),80)
  p=16; y,x=np.mgrid[0:p,0:p]; d=(np.cos(2*np.pi*(x+y)/p)+np.cos(2*np.pi*(x-y)/p))/2; v=128+118*np.sign(d)*abs(d)**.8; cv2.imwrite(O+'reticula.png',v.clip(0,255).astype(np.uint8))
  cv2.imwrite(O+'grao.png',np.clip(128+46*cv2.GaussianBlur(r.normal(0,1,(512,512)),(0,0),.8)*1.6,0,255).astype(np.uint8))
