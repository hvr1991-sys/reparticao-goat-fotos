"""Peças da colagem (v2, fiel à referência). uso: python3 dados/texturas.py  (na pasta do projeto)"""
import numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageEnhance
O='assets/img/';FOTO='../cr7-988-film/assets/img/cr7-a.png'
NAVY,AZUL,AMAR,PRETO='#1f2a6e','#3566d6','#FFD318','#0b0b0b'
hx=lambda c:np.array([int(c[i:i+2],16) for i in (1,3,5)],np.float32)
def ruido(R,w,h,ex,ey=None,oit=3):
    ey=ey or ex;a=np.zeros((h,w),np.float32);k=1
    for o in range(oit):
        sx,sy=max(2,ex//2**o),max(2,ey//2**o)
        n=Image.fromarray(R.random((h//sy+3,w//sx+3)).astype(np.float32)).resize((w+2*sx,h+2*sy),3).crop((sx,sy,sx+w,sy+h))
        a+=np.asarray(n)*k;k*=.5
    return (a-a.min())/(a.max()-a.min())
def blur(a,r):                            # gaussiano em ponto flutuante, por deslocamentos
    n=max(1,int(np.ceil(r*2.6)));k=np.exp(-.5*(np.arange(-n,n+1)/r)**2).astype(np.float32);k/=k.sum()
    for ex in (0,1):
        p=np.pad(a.astype(np.float32),[(n,n),(0,0)] if ex==0 else [(0,0),(n,n)],mode='edge');L=a.shape[ex]
        a=sum(k[i]*(p[i:i+L] if ex==0 else p[:,i:i+L]) for i in range(2*n+1))
    return a
def salva(rgb,a,nome,q=90):
    h,w=a.shape;im=np.zeros((h,w,4),np.uint8);im[...,:3]=(hx(rgb) if isinstance(rgb,str) else rgb.clip(0,255));im[...,3]=a.clip(0,1)*255
    Image.fromarray(im).save(O+nome,quality=q)
def ponto(w,h,p=11):                     # retícula a 45 graus: distância 0..1 ao centro do ponto
    y,x=np.mgrid[0:h,0:w];u,v=(x+y)/2**.5/p*1.0,(x-y)/2**.5/p*1.0
    return np.hypot(u%1-.5,v%1-.5)
def dobras(im,R,ys,xs):
    h,w=im.shape[:2]
    for y in ys: im[y-2:y+1]*=.80;im[y+1:y+3]*=1.10;im[y-26:y-2]*=np.linspace(1,.93,24)[:,None,None]
    for x in xs: im[:,x-2:x+1]*=.82;im[:,x+1:x+3]*=1.08;im[:,x-22:x-2]*=np.linspace(1,.94,20)[None,:,None]
W,H=1240,2080
# ---------- fundo A: azul-marinho impresso ----------
def fundoA():
    R=np.random.default_rng(1);g=ruido(R,W,H,5,oit=2);m=ruido(R,W,H,300,oit=4);f=ruido(R,W,H,60,260,oit=4)
    im=np.ones((H,W,3),np.float32)*hx(NAVY);d=ponto(W,H,8)
    k=((d<.10+.30*np.clip((m-.5)*2.4,0,1)*g)*.45)[...,None];im=im*(1-k*1.6)+hx('#4a78e8')*k*1.6
    im*=(.84+.24*g+.26*(f-.5)+.1*(m-.5))[...,None];im*=(1-.20*(ponto(W,H,8)>.60))[...,None]
    dobras(im,R,(330,860,1420),(300,620,960));Image.fromarray(im.clip(0,255).astype('uint8')).save(O+'fundo-a.jpg',quality=90)
# ---------- fundo B: tecido amarelo com camuflado de fitas e respingos ----------
def fundoB():
    R=np.random.default_rng(12);S=Image.new('L',(W,H),0);d=ImageDraw.Draw(S)
    def fita(cx,cy,c,l,a):
        u=np.array([np.cos(a),np.sin(a)]);v=np.array([-u[1],u[0]]);P=[]
        for s,t in ((-1,-1),(-.3,-1.12),(.4,-.9),(1,-1),(1.06,.1),(1,1),(.2,1.08),(-.4,.9),(-1,1)): P.append(tuple(np.array([cx,cy])+u*c*s*R.uniform(.92,1.06)+v*l*t*R.uniform(.85,1.12)))
        d.polygon(P,fill=255)
    for cx,cy,c,l,a in ((400,250,260,60,-.62),(640,150,180,50,-.6),(1000,560,190,90,1.25),(150,560,240,95,-.7),(960,620,320,58,-.62),(560,760,170,70,.9),(1090,900,240,100,1.5),(230,980,190,80,1.0),
        (640,1090,240,85,.75),(330,1320,250,95,-.55),(930,1290,220,100,1.2),(120,1600,190,120,.4),(520,1600,210,95,-.45),(1150,1560,120,70,-.9),(420,1860,230,70,-.35),(840,1990,200,50,.1),(60,150,170,60,1.2),(1130,120,130,70,.6)): fita(cx,cy,c,l,a)
    for _ in range(34):                   # respingos: furam e somam
        x,y=R.integers(0,W),R.integers(0,H);r=R.integers(7,26);v=int(S.getpixel((int(x),int(y))));d.ellipse((x-r,y-r*1.1,x+r,y+r*1.1),fill=0 if v else (255 if R.random()<.45 else 0))
    m=np.asarray(S.filter(ImageFilter.GaussianBlur(4)),np.float32)/255;m=((m+(ruido(R,W,H,90,oit=6)-.5)*1.25)>.5).astype(np.float32);m=blur(m,.9)
    g=ruido(R,W,H,5,oit=2);n=ruido(R,W,H,330,oit=5);y,x=np.mgrid[0:H,0:W]
    im=np.ones((H,W,3),np.float32)*hx(AMAR);im=im*(1-.45*np.clip((n-.45)*2,0,1)[...,None])+hx('#f0a800')*(.45*np.clip((n-.45)*2,0,1))[...,None]
    tec=.72+.28*((x%9<6)&(y%9<6))         # trama do tecido: o amarelo vaza no azul
    k=(m*tec*(.88+.12*g))[...,None];im=im*(1-k)+hx('#2f6bf0')*k
    im*=(.86+.18*g+.14*(n-.5))[...,None]
    im*=(1-.52*np.clip((.235+.05*(n-.5)-ponto(W,H,11))*9,0,1))[...,None]    # retícula preta por cima de tudo
    dobras(im,R,(410,1010,1560),(330,700,1010))
    T=Image.new('L',(W,H),0);d=ImageDraw.Draw(T)                    # costura e gola riscadas
    for q in range(2):
        d.arc((650+q*14,1290,900-q*14,1640-q*14),20,170,fill=230,width=4);d.line([(655+q*14,1470),(690+q*12,1330),(760,1300+q*14)],fill=230,width=4)
    for x0,y0,x1,y1 in ((250,1690,330,1730),(330,1730,410,1690),(300,1700,300,1900),(1000,1660,1010,1860),(960,1650,1120,1600),(120,860,260,800),(260,800,300,940)): d.line([(x0,y0),(x1,y1)],fill=200,width=3)
    t=(np.asarray(T,np.float32)/255)*(ruido(R,W,H,14,oit=3)>.42);im*=(1-.72*t)[...,None]
    Image.fromarray(im.clip(0,255).astype('uint8')).save(O+'fundo-b.jpg',quality=91)
# ---------- zebrado ----------
def zebra(nome,cor,w,h,seed,ex=120,ey=420,n=5,ab=.25):
    R=np.random.default_rng(seed);y,x=np.mgrid[0:h,0:w]
    f=ruido(R,w,h,ex*2,ey,oit=3)*2.6+x/ex*.55+np.sin(y/ey*5)*.35;t=np.abs((f*n/3)%1-.5)
    a=np.clip((ab-t)*30,0,1)*(ruido(R,w,h,5,oit=2)>.16);salva(cor,a*(.92),nome)
# ---------- trave: 3D em perspectiva, rede com barriga, impressa em duas cores ----------
def trave():
    R=np.random.default_rng(4);q=1240;im=Image.new('L',(q,q),0);d=ImageDraw.Draw(im)
    az,cz=-.92,6.6
    def P(x,y,z):
        X=x*np.cos(az)-z*np.sin(az);Z=x*np.sin(az)+z*np.cos(az)+cz;Y=y-1.75;c=.23;Y,Z=Y*np.cos(c)-(Z-cz)*np.sin(c)*1,Z+Y*np.sin(c)
        return (q*(.50+.93*X/Z),q*(.50-.93*Y/Z))
    def rede(p,nu,nv,b,cl,lw):
        p=[np.array(k,float) for k in p]
        def pt(u,v):
            o=(p[0]*(1-u)+p[1]*u)*(1-v)+(p[3]*(1-u)+p[2]*u)*v;o=o+np.array(b)*np.sin(np.pi*u)*np.sin(np.pi*v);return P(*o)
        for i in range(nu+1): d.line([pt(i/nu,j/24) for j in range(25)],fill=cl,width=lw)
        for i in range(nv+1): d.line([pt(j/40,i/nv) for j in range(41)],fill=cl,width=lw)
    w,h,t,b=2.3,2.35,.75,1.75
    rede([(-w,h,t),(w,h,t),(w,0,b),(-w,0,b)],46,24,(0,0,.32),150,2)
    rede([(-w,h,0),(w,h,0),(w,h,t),(-w,h,t)],46,8,(0,-.10,0),170,2)
    rede([(w,h,0),(w,h,t),(w,0,b),(w,0,0)],14,24,(-.12,0,0),185,3)
    rede([(-w,h,0),(-w,h,t),(-w,0,b),(-w,0,0)],14,24,(.12,0,0),235,3)
    for a,c in (((-w,0,0),(-w,h,0)),((-w,h,0),(w,h,0)),((w,h,0),(w,0,0))): d.line([P(*a),P(*c)],fill=255,width=17)
    for a,c in (((-w,h,t),(-w,0,b)),((w,h,t),(w,0,b)),((-w,h,0),(-w,h,t)),((w,h,0),(w,h,t)),((-w,0,b),(w,0,b)),((-w,0,0),(-w,0,b))): d.line([P(*a),P(*c)],fill=235,width=5)
    d.line([P(-w-2,0,0),P(w+3,0,0)],fill=90,width=4)
    s=720;l=np.asarray(im.resize((s,s),1),np.float32)/255
    som=ruido(R,s,s,300,12,oit=4);fx=np.clip(np.linspace(1.25,-.6,s),0,1)[:,None]*np.clip((som-.42)*3,0,1)     # arquibancada em faixas
    g=ruido(R,s,s,4,oit=2);k=np.clip(l*1.05+fx*.42+.10*(ponto(s,s,8)<.24)+(g-.5)*.16,0,1)[...,None]
    Image.fromarray((hx(AZUL)*1.12*(1-k)+hx(NAVY)*k).clip(0,255).astype('uint8')).crop((205,125,720,640)).resize((s,s),1).save(O+'trave.jpg',quality=92)
# ---------- papel rasgado ----------
def papel(nome,w,h,seed,cor,topo=.3,base=.10,rampa=0):
    R=np.random.default_rng(seed)
    b=(ruido(R,w,8,260,oit=4)[4]*topo+.02+rampa*np.clip(1-np.arange(w)/w*1.5,0,1)**.7)*h+ruido(R,w,8,14,oit=2)[3]*16;c=h-(ruido(R,w,8,200,oit=4)[4]*base)*h-ruido(R,w,8,12,oit=2)[3]*10
    y=np.arange(h)[:,None];a=np.clip(y-b,0,1)*np.clip(c-y,0,1)
    n=ruido(R,w,h,160,oit=6);gy,gx=np.gradient(blur(n,2)*170);luz=np.clip(.80+gx*.22-gy*.26,.35,1.12);d=ponto(w,h,9)
    tom=np.clip((1.02-luz)*1.5,0,1);k=np.clip(tom*.75+.55*(d<tom*.62),0,.92);k*=1-np.clip(1-(y-b)/(14+20*ruido(R,w,8,40)[4]),0,1)*.9
    salva(np.full((h,w,3),252.,np.float32)*(1-k[...,None])+hx(cor)*k[...,None],a,nome)
# ---------- pincelada preta ----------
def tinta(nome,w,h,seed):
    R=np.random.default_rng(seed);y,x=np.mgrid[0:h,0:w];u,v=x/w,y/h
    m=np.minimum.reduce([(u-.06)*3,(.94-u)*3,(v-.10-.25*u)*5,(.92-.18*u-v)*2.2]);f=ruido(R,w,h,60,16,oit=4)
    salva(PRETO,((m+(f-.55)*.8)>0).astype(np.float32),nome)
# ---------- grama ----------
def grama():
    R=np.random.default_rng(8);w,h=760,1130;e=2;b=ruido(R,w,h,130,oit=4);im=Image.new('RGB',(w*e,h*e),(16,38,20));d=ImageDraw.Draw(im)
    n=w*h//17;C=R.random(n)
    for i in range(n):
        x,y=R.integers(0,w),R.integers(0,h);t=(i/n)**1.5*(.45+.75*b[y,x])*(.55+.6*C[i]);a=R.normal(0,.75)-1.57;L=R.uniform(8,24);x2,y2=x+np.cos(a)*L*.55,y+np.sin(a)*L*.55;a+=R.normal(0,.5)
        c=tuple(int(v) for v in np.array([20,46,24])*(1-t)+np.array([104,146,78])*t);d.line([(x*e,y*e),(x2*e,y2*e),((x2+np.cos(a)*L*.5)*e,(y2+np.sin(a)*L*.5)*e)],fill=c,width=3)
    im=im.resize((w,h),1);y,x=np.mgrid[0:h,0:w];v=1.04-.42*np.clip(np.hypot((x/w-.5)*1.2,(y/h-.45))*1.3-.25,0,1)
    Image.fromarray((np.asarray(im,np.float32)*v[...,None]).clip(0,255).astype('uint8')).save(O+'grama.jpg',quality=92)
# ---------- atleta e estêncil ----------
def atleta():
    im=Image.open(FOTO).convert('RGBA').crop((0,0,443,700));p=im.convert('RGBa').resize((1108,1750),1).convert('RGBA');al=p.getchannel('A')
    c=p.convert('RGB').filter(ImageFilter.UnsharpMask(3,70,2));c=ImageEnhance.Contrast(c).enhance(1.10);c.putalpha(al.point(lambda v:int(max(0,min(255,(v-40)*1.25)))));c.save(O+'atleta.webp',quality=93)
def estencil():
    R=np.random.default_rng(3);c=Image.open(FOTO).convert('RGBA').crop((95,0,345,290));w=760;h=int(w*290/250);c=c.convert('RGBa').resize((w,h),1).convert('RGBA')
    a=np.asarray(c.getchannel('A'),np.float32)/255;f=Image.new('RGB',c.size,'white');f.paste(c,mask=c.getchannel('A'))
    r=np.asarray(f,np.float32);l=r[...,0]*.2+r[...,1]*.5+r[...,2]*.3;l=blur(l,2.6);loc=blur(l,46);y,x=np.mgrid[0:h,0:w]
    v=l*.55+(l-loc)*1.05+52
    lado=np.clip((.47-x/w)/.30,0,1)*np.clip((y/h-.16)/.2,0,1);v-=lado*62                       # luz de um lado só, como no estêncil da referência
    v-=np.clip((y/h-.60)/.10,0,1)*np.clip((.60-x/w)/.14+.3,0,1)*78                                # sombra embaixo do queixo e no pescoço
    g=ruido(R,w,h,5,oit=2)-.5;g2=ruido(R,w,h,34,14,oit=3)-.5;fim=np.clip((h-y)/90.,0,1)
    for i,(am,dl) in enumerate([(330,-150),(250,-85),(160,-35),(70,-8),(16,0)]):
        m=((v+g*am+g2*am*.6)<104+dl)&(a>.5)&(g2+fim*1.2>.35);salva(PRETO,blur(m.astype(np.float32),.8),f'st-{i}.webp')
if __name__=='__main__':
    from multiprocessing import Pool
    T=[(fundoA,()),(fundoB,()),(trave,()),(grama,()),(atleta,()),(estencil,()),(zebra,('zebra-azul.webp',AZUL,620,620,21)),(zebra,('zebra-amarela.webp',AMAR,160,980,22,70,260)),(zebra,('zebra-navy.webp',NAVY,660,230,23,90,260,5,.26)),
       (papel,('papel-1.webp',1240,470,31,'#5a62d8',.24,.16,.56)),(papel,('papel-2.webp',760,190,32,'#5a62d8',.35,.55)),(papel,('papel-3.webp',420,260,33,'#6a6a78',.35,.4)),(papel,('papel-4.webp',1240,300,34,'#8a8240',.28,.05)),(tinta,('tinta.webp',330,260,41))]
    with Pool(4) as p: [r.get() for r in [p.apply_async(f,a) for f,a in T]]
