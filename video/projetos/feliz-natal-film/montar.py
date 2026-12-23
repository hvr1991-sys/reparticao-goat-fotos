"""FELIZ NATAL (16:9): letreiro sólido atrás do apresentador e só contorno por cima dele.
Uso: python3 montar.py bruto.mp4 pasta_mattes saida.mkv [--quadros 1.2,3.4 pasta]"""
import sys,os,subprocess,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
AQ=os.path.dirname(os.path.abspath(__file__))
W,H=1920,1080; FPS=30000/1001
AM=np.array([5,195,252],np.float32)   # #FCC305 em BGR
SS=2; TR=2.4                           # supersampling; meia espessura do contorno
FONTE=AQ+'/assets/fonts/Archivo-Italic.ttf'

def larg(txt,wd,tam,gap):
    f=ImageFont.truetype(FONTE,tam); f.set_variation_by_axes(eixos(f,wd)); return f
def eixos(f,wd):
    return [900 if b'eight' in (a['name'] if isinstance(a['name'],bytes) else a['name'].encode()) else wd for a in f.get_variation_axes()]

def palavra(txt,x0,y0,x1,y1,gap=10):
    """Caixa das maiúsculas = (x0,y0)-(x1,y1); acento fica acima de y0. Escolhe a largura do eixo wdth
    da fonte (62-125) que preenche a caixa; o que faltar é escala leve."""
    alt=(y1-y0)*SS; lw=(x1-x0)*SS; g=gap*SS
    def monta(wd):
        f=ImageFont.truetype(FONTE,1000); f.set_variation_by_axes(eixos(f,wd))
        b=f.getbbox('H',anchor='ls'); tam=1000*alt/(-b[1])
        f=ImageFont.truetype(FONTE,tam); f.set_variation_by_axes(eixos(f,wd))
        pos=[];x=0
        for i,c in enumerate(txt):
            if c==' ': x+=alt*.16; continue
            bb=f.getbbox(c,anchor='ls')
            if pos:
                # espaçamento óptico: distância mínima real entre as letras vizinhas
                pc,px=pos[-1]; x=px+encosta(f,pc,c,alt)+g if txt[i-1]!=' ' else px+encosta(f,pc,c,alt)+g+alt*.2
            else: x=-bb[0]
            pos.append((c,x))
        c,x=pos[-1]; return f,pos,x+f.getbbox(c,anchor='ls')[2]
    lo,hi=62,125
    for _ in range(9):
        m=(lo+hi)/2; f,pos,L=monta(m)
        if L>lw: hi=m
        else: lo=m
    f,pos,L=monta(lo); esc=lw/L
    if abs(esc-1)>.03: print(f'{txt}: wdth {lo:.0f}, escala horizontal {esc:.2f}')
    M=(W*SS,H*SS); fill=np.zeros((H,W),np.float32); lin=np.zeros((H,W),np.float32)
    for c,x in pos:
        im=Image.new('L',(M[0]*2,M[1])); ImageDraw.Draw(im).text((x,y1*SS),c,font=f,fill=255,anchor='ls')
        a=np.array(im)
        a=cv2.warpAffine(a,np.float32([[esc,0,x0*SS],[0,1,0]]),M,flags=cv2.INTER_AREA if esc<1 else cv2.INTER_LINEAR)
        b=(a>127).astype(np.uint8)
        d=cv2.distanceTransform(b,cv2.DIST_L2,5)-cv2.distanceTransform(1-b,cv2.DIST_L2,5)
        # contorno para dentro da letra: o limite externo casa com o sólido
        o=np.clip(TR*SS+.5-np.abs(d-TR*SS),0,1)
        s=lambda z:cv2.resize(z.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
        fill=np.maximum(fill,s(a)/255); lin=np.maximum(lin,s(o))
    return fill,lin
_e={}
def encosta(f,a,b,alt):
    k=(a,b,round(f.size),tuple(np.round(f.getmask('H').size)))
    def perfil(c):
        w=int(alt*1.6);im=Image.new('L',(w,int(alt*1.4)));ImageDraw.Draw(im).text((int(alt*.3),int(alt*1.35)),c,font=f,fill=255,anchor='ls')
        return np.array(im)[::4]>127
    if k not in _e:
        A,B=perfil(a),perfil(b); r=A.shape[1]-np.argmax(A[:,::-1],1); l=np.argmax(B,1).astype(float)
        va,vb=A.any(1),B.any(1); r=np.where(va,r,-1e6)
        l=np.where(vb,l,1e6)
        # janela vertical para letras diagonais não se encaixarem demais
        n=max(1,int(len(r)*.10)); r2=np.array([r[max(0,i-n):i+n+1].max() for i in range(len(r))])
        _e[k]=float((r2-l).max())
    return _e[k]

ex=lambda p:1 if p>=1 else 0 if p<=0 else 1-2**(-10*p)*(1-p)
cub=lambda p:1-(1-min(max(p,0),1))**4
inn=lambda p:min(max(p,0),1)**3
# (texto, caixa, entra, dur, (dx,dy) de entrada, sai, dur, (dx,dy) de saída, extra)
E,D,C,B_=(-1,0),(1,0),(0,-1),(0,1)
R=[(18,362),(398,722),(758,1062)]
CENAS=[
 ('JINGLE',(24,*R[0],790),.20,.30,E,3.18,.17,E,''),('BELL',(1215,*R[0],1896),.64,.28,D,3.18,.17,D,''),
 ('JINGLE',(24,*R[1],900),1.08,.30,E,3.21,.17,E,''),('BELL',(1120,*R[1],1896),1.53,.28,D,3.21,.17,D,''),
 ('JINGLE',(24,*R[2],960),2.17,.30,E,3.24,.17,E,''),('BELL',(1030,*R[2],1896),2.62,.28,D,3.24,.17,D,''),
 ('CHEGOU',(24,24,376,800),3.36,.20,None,5.36,.2,C,'bate'),('O',(1230,24,376,1470),3.70,.18,None,5.36,.2,C,'bate'),
 ('NATAL',(24,436,1056,1896),4.03,.20,None,5.36,.2,B_,'bate'),
]
for i,r in enumerate(R):
    a,b=[(780,1190),(850,1110),(930,1000)][i]; q=i*3/FPS
    CENAS+=[('FELIZ',(24,*r,a),5.93+q,.36,E if i%2==0 else D,7.36+q/3,.17,E,''),
            ('NATAL',(b,*r,1896),5.93+q+.0,.36,E if i%2==0 else D,7.36+q/3,.17,D,'')]
CENAS+=[
 ('PAZ',(60,500,1052,1860),7.44,.28,E,8.12,.17,E,''),
 ('SAÚDE',(24,560,1056,1896),8.17,.30,D,9.55,.24,E,''),
 ('ANO',(24,24,480,800),10.46,.42,B_,11.55,.24,C,''),
 ('NOVO',(24,520,1056,1896),10.78,.42,B_,11.60,.24,C,''),
 ('BRILHAR',(24,500,1056,1896),13.32,.26,'cresce',14.42,.18,B_,'luz'),
]
def pos(c,t):
    """(dx,dy,escala,alfa)"""
    txt,cx,ti,di,ve,ts,ds,vs,exx=c
    if t<ti or t>=ts+ds: return None
    dx=dy=0;s=1;al=1
    p=(t-ti)/di
    if ve is None: s=1+.30*(1-ex(p)); al=min(1,p*4+.35)
    elif ve=='cresce': s=1+.16*(1-cub(p)); al=min(1,p*3+.25)
    else: dx=ve[0]*(1-cub(p))*1950; dy=ve[1]*(1-cub(p))*1120
    if t>ts: q=inn((t-ts)/ds); dx+=vs[0]*q*1950; dy+=vs[1]*q*1120
    return dx,dy,s,al
_c={}
def camada(c,t):
    p=pos(c,t)
    if p is None: return None
    k=(c[0],c[1])
    if k not in _c:
        x0,y0,y1,x1=c[1]; _c[k]=palavra(c[0],x0,y0,x1,y1)
    dx,dy,s,al=p; x0,y0,y1,x1=c[1]; cx,cy=(x0+x1)/2,(y0+y1)/2
    M=np.float32([[s,0,cx-s*cx+dx],[0,s,cy-s*cy+dy]])
    # rastro só na direção do movimento (obturador de 180 graus)
    a=pos(c,max(t-.25/FPS,c[2])); b=pos(c,t+.25/FPS) or p
    mx,my=abs(b[0]-a[0]),abs(b[1]-a[1]); out=[]
    for m in _c[k]:
        if dx or dy or s!=1: m=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR)
        if mx>1.5: n=int(min(mx,200))|1; m=cv2.blur(m,(n,1),borderType=cv2.BORDER_CONSTANT)
        if my>1.5: n=int(min(my,160))|1; m=cv2.blur(m,(1,n),borderType=cv2.BORDER_CONSTANT)
        out.append(m*al)
    return out
def zoom(t):
    if t<4.03: return 1.
    if t<5.36: return 1+.05*ex((t-4.03)/.30)
    p=min(max((t-5.36)/.5,0),1); return 1+.05*(1-p*p*(3-2*p))
xx=np.arange(W,dtype=np.float32)[None]; yy=np.arange(H,dtype=np.float32)[:,None]
# Luz (ajuste 1): curva que clareia meios-tons e luzes e mantém os pretos; nunca fica abaixo do original
_px=np.array([0,18,60,110,163,210,255],float); _py=np.array([0,18,71,137,196,233,255],float)
from scipy.interpolate import PchipInterpolator
LUZ=PchipInterpolator(_px,_py)(np.arange(256)).astype(np.float32)
FUNDO_LUZ,FUNDO_COR=.84,.78            # brilho e saturação do fundo antes da curva
def luz(I): return np.interp(I,np.arange(256),LUZ).astype(np.float32)
def quadro(I,a,t,fundo=None):
    z=zoom(t); I=I.astype(np.float32); a=a.astype(np.float32)/255
    a=np.clip((a-.04)/.92,0,1)
    F=I
    if fundo is not None:   # tira a cor da parede dos fios de cabelo semitransparentes
        m=(a>.02)&(a<.98)&(fundo[...,0]>=0); F=I.copy(); al=a[m][:,None]
        F[m]=np.clip((I[m]-(1-al)*fundo[m])/np.maximum(al,.12),I[m]*.55,I[m]+12)
    hs=I[600:730,1030:1230]; am=((hs[...,2]>120)&(hs[...,2]-hs[...,0]>70)&(hs[...,1]-hs[...,0]>50)).astype(np.uint8)
    am=cv2.morphologyEx(am,cv2.MORPH_OPEN,np.ones((2,2)))
    logo=np.zeros((H,W),np.float32); y,x=np.where(am)
    if len(x)>150:
        x0,x1=np.percentile(x,[2,98]); y0,y1=np.percentile(y,[2,98])
        cv2.rectangle(logo,(int(1030+x0-14),int(600+y0-16)),(int(1030+x1+14),int(600+y1+12)),1,-1); logo=cv2.GaussianBlur(logo,(0,0),2)
    if z!=1:
        M=np.float32([[z,0,(1-z)*990],[0,z,(1-z)*380]]); w=lambda m:cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        I,F,a,logo=w(I),w(F),np.clip(w(a),0,1),w(logo)
    g=I.mean(2,keepdims=True); fd=luz((g+(I-g)*FUNDO_COR)*FUNDO_LUZ); F=luz(np.clip(F,0,255))
    fill=np.zeros((H,W),np.float32); lin=fill.copy(); cor=np.broadcast_to(AM,(H,W,3))
    for c in CENAS:
        m=camada(c,t)
        if m is None: continue
        fill=np.maximum(fill,m[0]); lin=np.maximum(lin,m[1])
        if c[8]=='luz':
            p=(t-13.42)/.75
            if 0<p<1:
                u=(xx+yy*.35)-(-250+p*2750); f=np.exp(-(u/150)**2); q=np.exp(-(u/55)**2)
                cor=AM+(np.array([150,232,255],np.float32)-AM)*f[...,None]*.85; cor=cor+(255-cor)*q[...,None]*.9
    fd=fd*(1-fill[...,None])+cor*fill[...,None]
    o=fd*(1-a[...,None])+F*a[...,None]
    rosto=np.clip((yy-432*z+ (z-1)*0)/26,0,1)   # nenhum traço no rosto nem no cabelo
    l=(lin*a*rosto*(1-logo))[...,None]
    return np.clip(o*(1-l)+cor*l,0,255).astype(np.uint8)
def placa(src,pm):
    """fundo limpo (câmera parada): média dos quadros em que o apresentador não cobre o pixel"""
    c=cv2.VideoCapture(src);s=np.zeros((H,W,3),np.float64);n=np.zeros((H,W,1));i=0
    while 1:
        ok,f=c.read()
        if not ok:break
        if i%6==0:
            m=cv2.imread(f'{pm}/{i:04d}.png',0)
            if m is not None:
                k=(cv2.dilate(m,np.ones((7,7)))<5)[...,None]; s+=f*k; n+=k
        i+=1
    return np.where(n>2,s/np.maximum(n,1),-1).astype(np.float32)
if __name__=='__main__':
    src,pm,out=sys.argv[1:4]; fundo=placa(src,pm); c=cv2.VideoCapture(src)
    if '--quadros' in sys.argv:
        for t in map(float,sys.argv[5].split(',')):
            i=round(t*FPS); c.set(1,i); ok,f=c.read(); cv2.imwrite(f'{out}/q{t:05.2f}.jpg',quadro(f,cv2.imread(f'{pm}/{i:04d}.png',0),i/FPS,fundo))
        sys.exit()
    a,b=(int(x) for x in sys.argv[4].split('-')) if len(sys.argv)>4 else (0,10**6); c.set(1,a)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30000/1001','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','8','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
    for i in range(a,b):
        ok,f=c.read()
        if not ok:break
        p.stdin.write(quadro(f,cv2.imread(f'{pm}/{i:04d}.png',0),i/FPS,fundo).tobytes())
    p.stdin.close();sys.exit(p.wait())
