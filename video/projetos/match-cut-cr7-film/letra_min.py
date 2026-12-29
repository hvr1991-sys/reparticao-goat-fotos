# v5: lettering minimalista no estilo da referencia do dono (cr7-hilal-lettering.mov): numero amarelo que conta 1-2-3-4,
# "ANOS DE" branco + "CR7" amarelo saindo de tras do 4, tarja amarela que abre com "NA SPL" em preto. Tudo atras do atleta.
# uso: letra_min.py base mascaras folha.jpg [quadros]  |  ... final.mp4  |  ... quadro.png N
import io,sys,subprocess,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
cv2.setNumThreads(1)
B,MK,OUT=sys.argv[1:4];W,H,N=1920,1080,71
E,X0,Y0=.54,70,440                                  # escala do bloco e canto (px do quadro)
SK_X,SK_Y=.07,.052                                  # inclinacao medida na referencia
AM,BC,PT=[np.float32(c) for c in((0x18,0xd3,0xff),(255,255,255),(0x0b,0x0b,0x0b))]
f=TTFont('/home/user/reparticao-goat-fotos/kit/artes-goat/fonts/BarlowCondensed-Bold.woff2');f.flavor=None;TTF=io.BytesIO();f.save(TTF)
FT=ImageFont.truetype(io.BytesIO(TTF.getvalue()),1000);CAP=-FT.getbbox('H',anchor='ls')[1]
def glifo(ch):
    im=Image.new('L',(900,1100),0);ImageDraw.Draw(im).text((100,900),ch,font=FT,fill=255,anchor='ls');return np.array(im)
G={c:glifo(c) for c in set('1234ANOSDECR7PL')}
def linha(txt,h,x,tr=0):
    """posicoes (letra, x) com altura de maiuscula h; devolve tambem o x final"""
    o=[]
    for c in txt:
        if c!=' ':o.append((c,x))
        x+=FT.getlength(c)*h/CAP+tr
    return o,x-tr
HN,HL,HB,HT=430,200,178,122                         # numero, linha de cima, tarja, texto da tarja (medidas da referencia)
LN=FT.getlength('4')*HN/CAP
XL=LN+22
L1,XF=linha('ANOS DE CR7',HL,XL+6,3);AMAR=len('ANOSDE')
L2,XT=linha('NA SPL',HT,XL+36,4);XB=XT+34           # tarja do tamanho do texto
YL,YB=HL,HN                                         # bases: linha 1 em y=HL, tarja termina em y=HN
def mat(z,k=1.):                                    # bloco -> quadro (inclinado), z = respiro lento em torno do canto
    e=E*z;return np.float32([[e,-SK_X*e,X0+SK_X*e*HN],[-SK_Y*e,e,Y0+30]])
def por(c,h,x,y,A,clip=None):
    """desenha a letra c (altura h, base em x,y) ja no quadro final; mascara 0-1"""
    s=h/CAP;M=np.float32([[s,0,x-100*s],[0,s,y-900*s],[0,0,1]])
    T=np.vstack([A,[0,0,1]])@M;src=G[c];k=np.hypot(T[0,0],T[1,0])
    if k<.6:src=cv2.GaussianBlur(src,(0,0),.42/k)   # sem serrilhado
    return cv2.warpAffine(src,T[:2].astype('f4'),(W,H),flags=cv2.INTER_LINEAR).astype('f4')/255
def caixa(x0,y0,x1,y1,A):
    p=np.float32([[x0,y0],[x1,y0],[x1,y1],[x0,y1]]);q=(p@A[:,:2].T+A[:,2])
    m=np.zeros((H*2,W*2),np.uint8)
    if x1>x0:cv2.fillPoly(m,[np.round(q*2*16).astype(np.int32)],255,cv2.LINE_AA,4)
    return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255
out=lambda u:1-(1-np.clip(u,0,1))**4                # chega rapido e assenta
def suave(u):u=np.clip(u,0,1);return u*u*(3-2*u)
def camada(t):
    """lettering no instante t (em quadros): cor premultiplicada e alfa"""
    A=mat(1+.02*t/(N-1));C=np.zeros((H,W,3),'f4');a=np.zeros((H,W),'f4')
    def poe(m,cor):
        nonlocal C,a
        C=C*(1-m[...,None])+cor*m[...,None];a=a*(1-m)+m
    # linha 1: cada letra sai de tras do 4, da ultima para a primeira
    jan=caixa(LN+8,-80,3000,HL+25,A)
    if t>=15:
        for i,(c,x) in enumerate(L1):
            u=out((t-15-(len(L1)-1-i)*.75)/7.)
            if u>0:poe(por(c,HL,XL-190+(x-XL+190)*u,YL,A)*jan,AM if i>=AMAR else BC)
    # tarja abre da esquerda para a direita, texto sobe por dentro dela
    if t>=21:
        cx=caixa(XL,YB-HB,XL+(XB-XL)*out((t-21)/7.),YB,A);poe(cx,AM)
        for i,(c,x) in enumerate(L2):
            u=out((t-24-i*.8)/6.)
            if u>0:poe(por(c,HT,x,YB-(HB-HT)/2+(1-u)*HB,A)*cx,PT)
        s=(t-44)/11.                                # um brilho so, passando pela tarja
        if 0<s<1:
            xc=XL-60+(XB-XL+120)*s
            b=cv2.GaussianBlur(caixa(xc-30,YB-HB,xc+30,YB,A),(0,0),9)*cx*.7
            for i,(c,x) in enumerate(L2):b=b*(1-por(c,HT,x,YB-(HB-HT)/2,A))
            poe(b,BC)
    # numero: 1, 2, 3 batendo; 4 grande, encolhe, pisca branco e fica
    d,t0=('1',0) if t<3 else('2',3) if t<6 else('3',6) if t<9 else('4',9)
    if d!='4':z=1+.16*(1-out((t-t0+.6)/2.));cor=AM
    else:
        z=1+.62*(1-suave((t-11.5)/3.));w=np.clip(1-(t-14.5)/4.,0,1) if t>=14 else 0;cor=AM+(BC-AM)*w
    h=HN*z;m=por(d,h,(LN-FT.getlength(d)*h/CAP)/2+(z-1)*LN*.35,HN/2+h/2,A);poe(m,cor)
    return C,a
def lettering(j):
    n=14 if 14<j<34 else 5 if j<15 else 1;Q=[camada(j+k*.5/n) for k in range(n)]
    # os cortes 1/2/3/4 sao secos: meio quadro de obturador nunca cruza a troca
    return sum(q[0] for q in Q)/n,sum(q[1] for q in Q)/n
xx=np.mgrid[0:H,0:W][1].astype('f4')
SOMB=(.6+.4*suave((xx-650)/650))[...,None]        # so uma sombra leve do lado do texto; o resto fica natural
def comp(j):
    b=cv2.imread(f'{B}/{j:03d}.png').astype('f4');m=cv2.imread(f'{MK}/{j:03d}.png',0).astype('f4')/255
    m=np.clip((m-.06)/.88,0,1)
    C,a=lettering(j)
    o=b*SOMB
    o*=1-(cv2.GaussianBlur(a,(0,0),14)*.5)[...,None]
    o=o*(1-a[...,None])+C
    s=np.clip(cv2.GaussianBlur(m,(0,0),12)*.55,0,.5)*a # sombra dele so em cima das letras: separa amarelo de amarelo
    o*=1-s[...,None]
    return np.clip(o*(1-m[...,None])+b*m[...,None],0,255).astype('u1')
if __name__!='__main__':pass
elif OUT.endswith('.png'):cv2.imwrite(OUT,comp(int(sys.argv[4])))
elif OUT.endswith('.jpg'):
    fs=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else list(range(N));w_,c_=(640,3) if len(fs)<=15 else (400,5)
    def q(j):
        i=cv2.resize(comp(j),(w_,w_*9//16),interpolation=cv2.INTER_AREA);cv2.putText(i,str(j),(5,18),0,.6,(0,255,0),2);return i
    I=list(ThreadPoolExecutor(3).map(q,fs))
    while len(I)%c_:I.append(I[0]*0)
    cv2.imwrite(OUT,np.vstack([np.hstack(I[i:i+c_]) for i in range(0,len(I),c_)]))
else:
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24000/1001','-i','-','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as ex:
        for o in ex.map(comp,range(N)):ff.stdin.write(o.tobytes())
    ff.stdin.close();sys.exit(ff.wait())
