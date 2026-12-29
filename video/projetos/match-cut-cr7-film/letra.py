# v3: lettering vazado "4 ANOS / DE CR7 / NA SPL" entrelacado com o atleta.
# Linhas 1 e 3 passam ATRAS dele, a do meio passa NA FRENTE do corpo (a cabeca sai por cima).
# uso: letra.py base mascaras folha.jpg [quadros]   |   letra.py base mascaras final.mp4
import sys,json,subprocess,os,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
B,MK,OUT=sys.argv[1:4]
W,H,SS=1920,1080,2
F_='/home/user/reparticao-goat-fotos/kit/artes-goat/fonts/BarlowSemiCondensed-800.woff2'
f=TTFont(F_);f.flavor=None;f.save('fonte.ttf')
LIN=[('4 ANOS',52),('DE CR7',390),('NA SPL',728)];CAP=300;LARG=1800;TR=9
def linha(txt,y):
    ft=ImageFont.truetype('fonte.ttf',900);gl=[];x=0
    for i,ch in enumerate(txt):
        if ch==' ': x+=230;continue
        b=ft.getbbox(ch);gl.append((ch,x-b[0]));x+=b[2]-b[0]+62
    im=Image.new('L',(x-62,1100),0);d=ImageDraw.Draw(im)
    for ch,gx in gl:d.text((gx,60),ch,font=ft,fill=255)
    a=np.array(im);r=np.where(a.any(1))[0];a=a[r[0]:r[-1]+1]
    a=cv2.resize(a,(LARG*SS,CAP*SS),interpolation=cv2.INTER_AREA)
    P=np.zeros((H*SS,W*SS),np.uint8);x0=(W-LARG)//2*SS;P[y*SS:(y+CAP)*SS,x0:x0+LARG*SS]=a
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(TR*SS+1,)*2)
    return cv2.subtract(cv2.dilate(P,k),cv2.erode(P,k))
L=[linha(*l) for l in LIN]
A=np.clip(L[0].astype(int)+L[2],0,255).astype(np.uint8);Fr=L[1]
def zoom(m,z):
    M=np.float32([[z/SS,0,W/2*(1-z)],[0,z/SS,H/2*(1-z)]])
    # reduz com media (sem serrilhado): amostra em 2x e encolhe
    M2=M*2;o=cv2.warpAffine(m,M2,(W*2,H*2),flags=cv2.INTER_LINEAR);return cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255
P=np.load('pos.npz');q={}
for k in range(4):q.update({int(a):b for a,b in json.load(open(f'q{k}.json')).items()})
exec(open('ajustes.py').read()) if os.path.exists('ajustes.py') else None
CAB=globals().get('CAB',{});N=71
def cabeca(j):
    if j in CAB:return CAB[j]
    p=np.array(q[int(P['F'][j])])[:,:2]-5;s=P['S'][j];h=p[:11].mean(0);c=s*(h-P['SH'][j])+[P['X'][j],P['Y'][j]]
    return c[0],c[1]-.06*P['T'][j],.36*P['T'][j]
def comp(j,guia=False):
    b=cv2.imread(f'{B}/{j:03d}.png').astype('f4');m=cv2.imread(f'{MK}/{j:03d}.png',0).astype('f4')/255
    m=np.clip((m-.06)/.88,0,1)
    t=j/(N-1);a=zoom(A,1+.02*t);fr=zoom(Fr,1+.03*t)
    cx,cy,r=cabeca(j);yy,xx=np.mgrid[0:H,0:W];hd=np.clip((1.0-np.hypot((xx-cx)/r,(yy-cy)/(r*1.15)))*r/3,0,1).astype('f4')*m
    o=b*(1-.38*(1-m))[...,None]                                    # fundo mais escuro, atleta intacto
    for al,vis in((a,1-m),(fr,1-hd)):
        so=cv2.GaussianBlur(al,(0,0),9)*.75;so2=cv2.GaussianBlur(al,(0,0),2.2)*.55
        s_=np.clip(np.maximum(so,so2),0,1)*vis
        o=o*(1-s_[...,None])
        al=(al*vis)[...,None];o=o*(1-al)+255*al
    o=np.clip(o,0,255).astype('u1')
    if guia:cv2.ellipse(o,(int(cx),int(cy)),(int(r),int(r*1.15)),0,0,360,(255,0,255),3)
    return o
if __name__=='__main__':
    if OUT.endswith('.jpg'):
        fs=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else list(range(N));w,c=(480,4) if len(fs)<=24 else (320,6)
        def g(j):
            i=cv2.resize(comp(j,'guia' in sys.argv),(w,w*9//16),interpolation=cv2.INTER_AREA);cv2.putText(i,str(j),(5,18),0,.6,(0,255,0),2);return i
        I=list(ThreadPoolExecutor(3).map(g,fs))
        while len(I)%c:I.append(I[0]*0)
        cv2.imwrite(OUT,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
    else:
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24000/1001','-i','-','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
        with ThreadPoolExecutor(4) as ex:
            for o in ex.map(comp,range(N)):ff.stdin.write(o.tobytes())
        ff.stdin.close();sys.exit(ff.wait())
