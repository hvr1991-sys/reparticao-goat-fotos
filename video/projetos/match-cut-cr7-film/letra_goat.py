# v4: lettering padrao GOAT, cheio, todo ATRAS do atleta. "4 ANOS" amarelo gigante + "DE CR7 NA SPL" branco.
# uso: letra_goat.py base mascaras folha.jpg [quadros]  |  letra_goat.py base mascaras final.mp4  |  ... quadro.png N
import io,sys,subprocess,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
B,MK,OUT=sys.argv[1:4];W,H,SS,N=1920,1080,2,71
f=TTFont('/home/user/reparticao-goat-fotos/kit/artes-goat/fonts/BarlowCondensed-Bold.woff2');f.flavor=None;TTF=io.BytesIO();f.save(TTF)
def bloco(txt,x0,x1,y0,y1,tr=0):
    """texto ajustado exatamente na caixa (px do quadro final)"""
    ft=ImageFont.truetype(io.BytesIO(TTF.getvalue()),900);d0=ImageDraw.Draw(Image.new('L',(9,9)));x=0;g=[]
    for ch in txt:g.append((ch,x));x+=ft.getlength(ch)+tr
    im=Image.new('L',(int(x)+200,1200),0);d=ImageDraw.Draw(im)
    for ch,gx in g:d.text((gx+60,60),ch,font=ft,fill=255)
    a=np.array(im);r=np.where(a.any(1))[0];c=np.where(a.any(0))[0];a=a[r[0]:r[-1]+1,c[0]:c[-1]+1]
    print(txt,'esticado na altura x%.2f'%(((y1-y0)/a.shape[0])/((x1-x0)/a.shape[1])))
    P=np.zeros((H*SS,W*SS),np.uint8);P[y0*SS:y1*SS,x0*SS:x1*SS]=cv2.resize(a,((x1-x0)*SS,(y1-y0)*SS),interpolation=cv2.INTER_AREA);return P
Y1,Y2=(70,650),(705,930)
AM=bloco('4 ANOS',60,1860,*Y1)
BR=np.maximum(bloco('DE CR7 NA',60,1115,*Y2),bloco('SPL',1500,1860,*Y2))   # o vao fica onde o corpo dele termina
def zoom(m,z):
    M=np.float32([[z/SS*2,0,W*(1-z)],[0,z/SS*2,H*(1-z)]])
    o=cv2.warpAffine(m,M,(W*2,H*2),flags=cv2.INTER_LINEAR);return cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255
yy,xx=np.mgrid[0:H,0:W].astype('f4')
g=np.clip((yy-Y1[0])/(Y1[1]-Y1[0]),0,1)[...,None]                       # degrade amarelo GOAT (BGR)
c0,c1,c2=[np.array(c,'f4') for c in((0x75,0xe7,0xff),(0x18,0xd3,0xff),(0x00,0xae,0xe6))]
AMC=np.where(g<.45,c0+(c1-c0)*g/.45,c1+(c2-c1)*np.maximum(g-.45,0)/.55)
def comp(j):
    b=cv2.imread(f'{B}/{j:03d}.png').astype('f4');m=cv2.imread(f'{MK}/{j:03d}.png',0).astype('f4')/255
    if j in(14,15,16,50,51,52):                                            # tira o reflexo roxo do painel de LED
        k=np.clip((np.minimum(b[...,0],b[...,2])-b[...,1]-8)/30,0,1)[...,None];b=b*(1-k)+(b.mean(2,keepdims=True)*np.float32([.8,.95,1.2]))*k
    m=np.clip((m-.06)/.88,0,1);z=1+.025*j/(N-1);a,w=zoom(AM,z),zoom(BR,z)
    cz=b.mean(2,keepdims=True);o=(b*.55+cz*.45)*.42                        # fundo escuro e sem cor: so o CR7 e as letras brilham
    t=np.maximum(a,w);o*=1-(np.roll(cv2.GaussianBlur(t,(0,0),16),10,0)*.6)[...,None]
    br=np.exp(-((xx+.35*yy-(-300+(j-16)/30*2700))/110)**2)[...,None]*.75     # brilho que passa uma vez
    o=o*(1-a[...,None])+(AMC+(255-AMC)*br)*a[...,None]
    o=o*(1-w[...,None])+np.float32([245,245,245])*w[...,None]
    s1=cv2.GaussianBlur(m,(0,0),26);s2=cv2.GaussianBlur(m,(0,0),7)          # sombra dele nas letras: separa camisa amarela de letra amarela
    o*=1-np.clip(s1*.75+s2*.45,0,.88)[...,None]
    return np.clip(o*(1-m[...,None])+b*m[...,None],0,255).astype('u1')
if OUT.endswith('.png'):cv2.imwrite(OUT,comp(int(sys.argv[4])))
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
