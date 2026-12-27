# Gera as texturas do vídeo (papel, retícula, listras, papel rasgado, grama, rede, estêncil).
# uso: python3 dados/texturas.py <pasta com grito.png e lingua.png recortados (BiRefNet)> <foto original do grito>
import sys,numpy as np
from PIL import Image,ImageFilter,ImageDraw
R=np.random.default_rng(993); O='assets/img/'; C=sys.argv[1]
def ruido(w,h,esc,oit=3):
    a=np.zeros((h,w),np.float32);k=1
    for o in range(oit):
        s=max(2,esc//2**o);n=Image.fromarray(R.random((h//s+3,w//s+3)).astype(np.float32)).resize((w,h),3)
        a+=np.asarray(n)*k;k*=.5
    return (a-a.min())/(a.max()-a.min())
def hexa(c): return np.array([int(c[i:i+2],16) for i in (1,3,5)],np.float32)
W,H=1280,2120
yy,xx=np.mgrid[0:H,0:W]
ret=(((xx+yy)%14-7)**2+((xx-yy)%14-7)**2)          # retícula a 45 graus
def fundo(base,mancha,escuro,nome,forca,azuis=None):
    g=ruido(W,H,14,3);gg=ruido(W,H,420,4);p=ruido(W,H,260,5)
    im=np.ones((H,W,3),np.float32)*hexa(base)
    # retalhos de cor recortados à mão, impressos em retícula
    m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m)
    for _ in range(26):
        x,y=R.integers(-100,W),R.integers(-100,H);s=R.integers(50,190);n=R.integers(5,9);a=np.sort(R.random(n)*6.283)
        d.polygon([(x+np.cos(t)*s*R.uniform(.5,1.25),y+np.sin(t)*s*R.uniform(.5,1.4)) for t in a],fill=255)
    if azuis: m2=Image.new('L',(W,H),0);d=ImageDraw.Draw(m2)
    pos=[(520,170),(1000,1700),(380,1800),(60,1790)] if azuis else [(R.integers(0,W),R.integers(0,H)) for _ in range(7)]  # no amarelo, longe do rosto e do número
    for x,y in pos:
        d.line([(x,y),(x+R.integers(160,300),y-R.integers(110,200))],fill=255,width=int(R.integers(40,70)))
    m=np.asarray(m.filter(ImageFilter.GaussianBlur(5)),np.float32)/255
    m=((m+(ruido(W,H,40,3)-.5)*.5)>.5)
    k=(m*forca*(.72+.28*(ret<34)))[...,None]
    im=im*(1-k)+hexa(mancha)*k
    if azuis:  # as fitas saem em azul, chapadas
        f=((np.asarray(m2.filter(ImageFilter.GaussianBlur(4)),np.float32)/255+(ruido(W,H,30,3)-.5)*.5)>.5)&(ruido(W,H,7,2)>.3)
        im=im*(1-f[...,None])+hexa(azuis)*f[...,None]
    im*=(.90+.12*g+.10*(gg-.5))[...,None]
    im=im*(1-.16*((ret<13)[...,None]))+hexa(escuro)*(.16*((ret<13)[...,None]))
    # dobras de papel
    for y in (520,1060,1600): im[y-1:y+1]*=.86; im[y+1:y+3]*=1.07
    for x in (426,853): im[:,x-1:x+1]*=.88; im[:,x+1:x+3]*=1.06
    Image.fromarray(im.clip(0,255).astype('uint8')).save(O+nome,quality=90)
fundo('#1b2f86','#24409f','#0b1440','fundo-azul.jpg',.9)
fundo('#FFD318','#f2a900','#a87d00','fundo-amarelo.jpg',.95,'#2443b4')
def rgba(cor,a,nome,q=88):
    im=np.zeros(a.shape+(4,),np.uint8);im[...,:3]=hexa(cor) if isinstance(cor,str) else cor;im[...,3]=(a.clip(0,1)*255);Image.fromarray(im).save(O+nome,quality=q)
# listras orgânicas
n=ruido(620,620,150,3);l=np.abs((n*9)%1-.5);l=np.clip((.2-l)*22,0,1)
gr=ruido(620,620,6,2);rgba('#FFD318',l*(gr>.22),'listras-amarelas.webp');rgba('#0b1440',l*(gr>.22),'listras-azuis.webp')
# papel rasgado: borda de fibra branca
def rasgo(w,h,nome,seed):
    y=np.arange(h)[:,None];x=np.linspace(0,1,w)
    b=ruido(w,8,190,5)[4]*h*.42+ruido(w,8,16,2)[3]*22+h*.12
    b2=b+16+ruido(w,8,50,3)[4]*46
    ab=np.clip((y-b)/1.6,0,1)*np.clip((h-30-ruido(w,8,60,3)[2]*60-y)/2,0,1)
    fib=np.clip((b2-y)/5,0,1);t=ruido(w,h,24,4);v=ruido(w,h,5,2)
    c=(236+18*(t-.5)+22*(v-.5))[...,None]*np.array([1,1,.97])
    c=c*(1-fib[...,None])+ (252*fib)[...,None]
    dob=np.abs(ruido(w,h,130,3)-.5);c*=(1-.07*np.clip(.05-dob,0,1)/.05)[...,None]
    rgba(c.clip(0,255),ab,nome)
rasgo(1240,420,'rasgo1.webp',1);rasgo(1240,360,'rasgo2.webp',2)
# grama
def grama(w,h,c0,c1,nome):
    b=ruido(w,h,90,3);im=Image.new('RGB',(w,h),tuple(int(v) for v in hexa(c0)));d=ImageDraw.Draw(im);A,B=hexa(c0),hexa(c1)
    for _ in range(w*h//42):
        x,y=R.integers(0,w),R.integers(0,h);t=R.random()**1.6*.9+.1*b[y,x];t2=R.normal(0,.5)-1.57;L=R.integers(9,26)
        d.line([(x,y),(x+np.cos(t2)*L,y+np.sin(t2)*L)],fill=tuple(int(v) for v in A*(1-t)+B*t),width=2)
    im.save(O+nome,quality=88)
grama(860,1000,'#0a1238','#2c4cc0','grama-azul.jpg')
# trave com rede em perspectiva sobre quadrado amarelo
q=640;im=Image.new('RGB',(q*2,q*2),'#FFD318');d=ImageDraw.Draw(im)
F=[(230,330),(1010,250),(1040,1010),(250,930)];Bk=[(430,430),(1140,370),(1190,960),(470,900)]
def L(p,r,t): return (p[0]+(r[0]-p[0])*t,p[1]+(r[1]-p[1])*t)
def malha(a,b,c,e,nu,nv):
    for i in range(nu+1): d.line([L(a,b,i/nu),L(e,c,i/nu)],fill='#14246b',width=4)
    for i in range(nv+1): d.line([L(a,e,i/nv),L(b,c,i/nv)],fill='#14246b',width=4)
malha(*Bk,15,12);malha(F[0],F[1],Bk[1],Bk[0],15,5);malha(F[0],Bk[0],Bk[3],F[3],5,12);malha(F[1],Bk[1],Bk[2],F[2],5,12)
d.line([F[3],F[0],F[1],F[2]],fill='#0b1440',width=26,joint='curve')
im=np.asarray(im.resize((q,q),1),np.float32);y,x=np.mgrid[0:q,0:q];g=ruido(q,q,6,2)
im*=(.88+.2*g)[...,None];im[(((x+y)%8-4)**2+((x-y)%8-4)**2)<7]*=.9
Image.fromarray(im.clip(0,255).astype('uint8')).save(O+'trave.jpg',quality=90)
# estêncil (alto contraste) com 5 estágios de granulado para a entrada
def estencil(arq,caixa,larg,nome,lim,cor='#0b0b0b'):
    im=Image.open(f'{C}/{arq}.png').crop(caixa);im=im.resize((larg,int(im.height*larg/im.width)),1)
    a=np.asarray(im.getchannel('A'),np.float32)/255
    f=Image.new('RGB',im.size,'white');f.paste(im,mask=im.getchannel('A'))
    l=np.asarray(f.convert('L').filter(ImageFilter.GaussianBlur(2.2)),np.float32)
    loc=np.asarray(f.convert('L').filter(ImageFilter.GaussianBlur(larg/11)),np.float32)
    v=l*.72+(l-loc)*.75+18
    g=ruido(*im.size,5,2)-.5
    for i,(amp,dl) in enumerate([(330,-120),(260,-70),(170,-30),(80,-8),(22,0)]):
        m=((v+g*amp)<lim+dl)&(a>.5)
        A=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8));rgba(cor,np.asarray(A,np.float32)/255,f'{nome}-{i}.webp')
estencil('grito',(560,180,1130,860),900,'st-grito',112)
estencil('lingua',(700,0,1210,560),800,'st-lingua',112)
# foto do grito (com o fundo original) no formato do cartão
im=Image.open(sys.argv[2]).convert('RGB').crop((330,60,1230,1080));im.save(O+'foto-grito.jpg',quality=93);print(im.size)
