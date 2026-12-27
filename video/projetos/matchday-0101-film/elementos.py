"""Gera os elementos do estilo (papel, retícula, letras pixeladas, pinceladas, escudos em traço, blocos de transição)."""
import numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
rng=np.random.default_rng(7);O='assets/img/'
AM=(255,199,24);AZ=(62,112,222);OURO=(196,152,36)
def noise(h,w,s):
    n=rng.random((h//s+3,w//s+3)).astype('f4');return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)
def salva(rgb,a,nome):
    h,w=a.shape;im=np.zeros((h,w,4),'u1');im[...,:3]=rgb;im[...,3]=(a.clip(0,1)*255);Image.fromarray(im).save(O+nome,optimize=True)
def rugosa(m,amp=.55):
    h,w=m.shape;b=cv2.GaussianBlur(m,(0,0),7)
    n=noise(h,w,9)*.6+noise(h,w,24)*.4-.5
    return cv2.GaussianBlur(((b+n*amp)>.5).astype('f4'),(0,0),.8)
def desgaste(h,w):  # falhas de tinta
    n=noise(h,w,5)*.5+noise(h,w,60)*.5;v=noise(h,w,3)
    return 1-((n>.74).astype('f4')*.35)-((v>.93).astype('f4')*.25)
def reticula(m,p=9,r=.40):
    h,w=m.shape;y,x=np.mgrid[:h,:w].astype('f4');u=(x+y)/2**.5;v=(x-y)/2**.5
    d=np.hypot((u%p)-p/2,(v%p)-p/2);return m*(1-(d<p*r).astype('f4')*.0-((d<p*r).astype('f4'))*.42)
def forma(m,cor,nome):
    m=rugosa(m);h,w=m.shape
    salva(cor,m*desgaste(h,w),nome+'.png');salva(cor,reticula(m,12,.36),nome+'-ret.png')
S=1500
p=np.load('assets/saudi.npy')
im=Image.new('L',(S,S),0);ImageDraw.Draw(im).polygon([tuple(q) for q in (p*1380+60)],fill=255);forma(np.array(im)/255.,AM,'mapa')
forma(np.array(im)/255.,(120,158,228),'mapa-az')
im=Image.new('L',(S,S),0);d=ImageDraw.Draw(im);d.ellipse((70,70,1430,1430),fill=255);d.ellipse((430,20,1500,1090),fill=0);forma(np.array(im)/255.,AZ,'lua')
# escudo amarelo cheio (fundo do 01/01)
im=Image.new('L',(1000,1200),0);ImageDraw.Draw(im).polygon([(90,190),(230,170),(500,60),(770,170),(910,190),(910,820),(840,960),(620,1060),(500,1150),(380,1060),(160,960),(90,820)],fill=255);m=np.array(im)/255.;m=rugosa(m,.3);salva(AM,m*desgaste(1200,1000),'escudo-am.png')
# pinceladas
def pincel(w,h,cor,nome):
    y,x=np.mgrid[:h,:w].astype('f4');n=noise(h,w,14);f=cv2.resize(rng.random((h//3+1,w//160+2)).astype('f4'),(w,h),interpolation=cv2.INTER_LINEAR)
    e=np.minimum(x/60,(w-x)/110)+(f-.5)*3.2;e2=np.minimum(y,h-y)/16+(n-.5)*1.5
    a=((e>.6)&(e2>.5)).astype('f4')*(.78+.22*(f>.35));c=np.clip(np.array(cor)[None,None]*(.72+.5*f[...,None]),0,255);a=cv2.GaussianBlur(a,(0,0),.9)
    im=np.dstack([c,a*255]).astype('u1');Image.fromarray(im).save(O+nome)
pincel(1000,150,OURO,'pincel-ouro.png');pincel(1000,150,(38,74,170),'pincel-azul.png');pincel(1300,210,AM,'pincel-am.png')
# letras serifadas pixeladas
SE='/tmp/w/nr600.ttf';SF='/tmp/w/nr400.ttf'
def pix(t,alt,px,cor,nome,cheia=True,traco=1,fonte=SE):
    f=ImageFont.truetype(fonte,int(alt/px));b=f.getbbox(t);w,h=b[2]-b[0]+8,b[3]-b[1]+8
    i=Image.new('L',(w,h),0);ImageDraw.Draw(i).text((4-b[0],4-b[1]),t,font=f,fill=255);m=(np.array(i)>110)
    if not cheia: m=nd.binary_dilation(m,iterations=traco)&~m
    m=np.kron(m,np.ones((px,px))).astype('f4');n=noise(*m.shape,6)
    salva(cor,m*(1-(n>.86)*.18 if cheia else 1),nome+'.png')
PR=(14,14,14)
for t,n in(('ANO','ano'),('NOVO','novo'),('CLÁS','clas'),('SICO','sico')): pix(t,470,7,AM if n in('ano','novo') else (14,14,14),'t-'+n)
for t,n,a,px,cor in(('AL NASSR','nassr',310,4,PR),('AL HILAL','hilal',310,4,AZ),('01','d01',620,5,PR),('/01','m01',620,5,AZ),('RIADE','riade',300,4,AZ)): pix(t,a,px,cor,'c-'+n)  # sempre preenchidas (ajuste 1)
pix('43',620,7,AZ,'n43');pix('40',620,7,AM,'n40')
# escudos em traço
b=np.array(Image.open('../../../fotos/75a8f038-f447-4692-bf20-738850f5dbf2-j222/2.png').convert('RGBA'))[...,3]/255.
ys,xs=np.where(b>.5);b=b[ys.min():ys.max()+1,xs.min():xs.max()+1];b=cv2.resize(b.astype('f4'),None,fx=2.4,fy=2.4,interpolation=cv2.INTER_CUBIC);b=np.pad(b,20);b=(cv2.GaussianBlur(b,(0,0),2.5)>.5)
l=nd.binary_dilation(b,iterations=4)&~nd.binary_erosion(b,iterations=3)
salva(PR,cv2.GaussianBlur(l.astype('f4'),(0,0),.8),'escudo-hilal.png');salva(PR,cv2.GaussianBlur(b.astype('f4'),(0,0),.8),'escudo-hilal-cheio.png')
a=np.array(Image.open('../../../fotos/51c85d4e-7c2f-408c-b649-421251923753-j151/3.png').convert('L').crop((66,628,232,794))).astype('f4')
a=cv2.resize(a,None,fx=5.4,fy=5.4,interpolation=cv2.INTER_CUBIC);a=cv2.GaussianBlur(a,(0,0),1.6);k=1/(1+np.exp((a-128)/7));H,W=k.shape
y,x=np.mgrid[:H,:W];lab,_=nd.label(k>.5);r=np.hypot(x-W/2,y-H/2);k[r>W*.478]=0
salva(PR,k,'escudo-nassr.png')
# papel
h,w=1920,1080;g=(noise(h,w,2)-.5)*5+(noise(h,w,24)-.5)*2.5+(noise(h,w,300)-.5)*4+rng.normal(0,1.6,(h,w))
Image.fromarray((np.array([253,240,228])[None,None]+g[...,None]).clip(0,255).astype('u1')).save(O+'papel.jpg',quality=90)
g=np.zeros((960,960,4),'u1');n=rng.normal(0,1,(960,960));g[...,:3]=np.where(n[...,None]>0,255,0);g[...,3]=(np.abs(n)*13).clip(0,60);Image.fromarray(g).save(O+'grao.png')
# blocos de transição (6 quadros): degraus pixelados com retícula
c=40
for i,cv in enumerate([.70,.56,.44,.36,.52,.68]):
    n=cv2.resize(rng.random((9,4)).astype('f4'),(1080//c,1920//c),interpolation=cv2.INTER_CUBIC)*.85+rng.random((1920//c,1080//c))*.15
    m=np.kron((n>cv).astype('f4'),np.ones((c,c)));q=cv2.resize(rng.random((7,3)).astype('f4'),(1080//c,1920//c),interpolation=cv2.INTER_CUBIC);q=np.kron((q>.5).astype('u1'),np.ones((c,c),'u1'))
    cor=np.where(q[...,None]==1,np.array([245,232,0]),np.array([150,190,255] if i%2 else [255,199,24]));a=reticula(m,14,.38)
    Image.fromarray(np.dstack([cor,a*255]).astype('u1')).save(O+f'bloco{i}.png',optimize=True)
