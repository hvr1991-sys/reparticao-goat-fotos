"""Acabamento: EXR -> brilho, raios, aberração, grão, cor. Uso: pos.py <pasta exr> <pasta png> [quadros]"""
import os,sys,glob,OpenEXR   # pip install OpenEXR opencv-python-headless
import cv2,numpy as np
from multiprocessing import Pool
cv2.setNumThreads(1); I,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True)
CL={4:.5,150:.75,165:.6,180:.3,105:.55}   # clarões nas pancadas (quadro: força)
GL={104:46,105:70,106:26,164:22,165:40}
def tom(x):   # reto até 0,72 e ombro macio até 1, sem mudar o tom do amarelo; só o que estoura muito vai para o branco
    k=.72; m=np.maximum(x.max(2,keepdims=True),1e-5); n=np.where(m<k,m,k+(1-k)*(1-np.exp(-(m-k)/(1-k)*.55))); y=x*(n/m)
    b=np.clip((m-3)/22,0,.8); return y*(1-b)+n*b
def um(p):
    f=int(os.path.basename(p)[:4]); im=OpenEXR.File(p).channels()['RGB'].pixels[...,::-1].astype(np.float32); im=np.nan_to_num(np.clip(im,0,60)); im=im if im.shape[1]==1920 or '--cru' in sys.argv else cv2.resize(im,(1920,1080),interpolation=cv2.INTER_CUBIC).clip(0); h,w=im.shape[:2]; e=w/1920
    q=cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA); lum=q.max(2,keepdims=True); br=np.minimum(q*np.clip((lum-.85)/np.maximum(lum,1e-3),0,1),7)
    G=lambda a,s:cv2.GaussianBlur(a,(0,0),s*e/4)
    b=.26*G(br,9)+.16*G(br,34)+.12*G(br,110)
    st=cv2.GaussianBlur(br,(0,0),sigmaX=150*e/4,sigmaY=1.1)*.16*np.array([.55,.85,1.1],np.float32)   # risco horizontal de lente
    ra=br.copy(); 
    for n in range(4):   # raios de luz a partir do centro
        z=1+.05*2**n; M=np.float32([[1/z,0,(1-1/z)*w/8],[0,1/z,(1-1/z)*h/8]]); ra=(ra+cv2.warpAffine(ra,M,(w//4,h//4),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP))/2
    b=b+st+.10*ra; im=im+cv2.resize(b,(w,h),interpolation=cv2.INTER_CUBIC).clip(0)
    c=next((v*np.exp(-(f-k)/2.2) for k,v in CL.items() if 0<=f-k<9),0)
    if f in GL:   # corte em fatias (assinatura da referência) na revelação e na batida do título
        q=np.random.default_rng(f*7); a=GL[f]*e; y0=0
        while y0<h:
            y1=min(h,y0+int(q.integers(18,120)*e)+1); d=int(q.normal(0,a)) if q.random()<.6 else 0
            for k_,x_ in((0,-a*.25),(1,0),(2,a*.25)): im[y0:y1,:,k_]=np.roll(im[y0:y1,:,k_],int(d+x_),1)
            y0=y1
    y,x=np.mgrid[0:h,0:w].astype(np.float32); r2=((x/w-.5)**2*1.1+(y/h-.5)**2*.9)
    if c>.02: im=im*(1+c)+np.array([.10,.55,.8],np.float32)*c*.22*np.exp(-r2*7)[...,None]
    ca=1+(.0004+.0030*c)   # aberração cromática só nas bordas
    for k,s in((0,1/ca),(2,ca)): im[...,k]=cv2.warpAffine(im[...,k],np.float32([[s,0,(1-s)*w/2],[0,s,(1-s)*h/2]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    im*=(1-.75*np.clip(r2-.08,0,1))[...,None]*1.06; im=tom(im)
    s=np.where(im<=.0031308,im*12.92,1.055*np.power(np.maximum(im,1e-6),1/2.4)-.055); s=np.clip(s,0,1); s=s*.86+.14*(s*s*(3-2*s))
    g=np.random.default_rng(f).normal(0,1,(h,w)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),.7); s+=(g*.013*(1-.5*s.mean(2)))[...,None]
    if f<2: s*=0
    cv2.imwrite(f'{O}/{f:04d}.png',(s.clip(0,1)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
if __name__=='__main__':
    L=sorted(x for x in glob.glob(I+'/????.exr')); 
    if len(sys.argv)>3: a,b=map(int,sys.argv[3].split('-')); L=[x for x in L if a<=int(os.path.basename(x)[:4])<=b]
    L=[x for x in L if len(sys.argv)>3 or not os.path.exists(f'{O}/{os.path.basename(x)[:4]}.png')]
    with Pool(4) as p: p.map(um,L)
