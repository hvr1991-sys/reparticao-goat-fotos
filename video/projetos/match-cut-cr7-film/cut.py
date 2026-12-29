import json,numpy as np,cv2,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
exec(open('edl.py').read())
p={}
for k in range(4): p.update({int(a):b for a,b in json.load(open(f'q{k}.json')).items()})
ss=[0,17,37,52,88,124,158,189,232,261,302,356,404,448,548]
Z={0:[(0,310)],17:[(17,380),(26,410),(36,435)],37:[(37,365),(51,300)],52:[(52,240),(87,230)],88:[(88,290),(100,255),(123,250)],124:[(124,300),(157,270)],158:[(158,235),(170,248),(182,296),(188,310)],
189:[(189,300),(195,315),(205,270),(215,250),(231,225)],232:[(232,300),(260,250)],261:[(261,560),(270,480),(285,405),(301,375)],302:[(302,680),(310,640),(318,570),(323,530),(330,480),(335,400),(340,370),(345,330),(355,330)],
356:[(356,280)],404:[(404,560),(409,500),(413,430),(418,390),(424,330),(430,290),(447,300)],448:[(448,470),(465,430),(500,440),(513,400),(525,370),(547,390)]}
sh=np.array([(np.array(p[i][11][:2])+p[i][12][:2])/2 for i in range(548)])
for k_,v_ in OV.items(): sh[k_]=v_
size=np.zeros(548)
for a,b in zip(ss,ss[1:]):
    z=np.array(Z[a],float);n=np.arange(a,b);size[a:b]=np.interp(n,z[:,0],z[:,1])
    for c in(0,1):
        v=sh[a:b,c].copy();m=np.array([np.median(np.r_[v[max(0,j-3):j+4]]) for j in range(len(v))])
        bad=abs(v-m)>45; g=np.where(~bad)[0]; v=np.interp(np.arange(len(v)),g,v[g])
        e=np.pad(v,3,mode='reflect',reflect_type='odd');w=np.exp(-np.arange(-3,4)**2/2.);sh[a:b,c]=np.convolve(e,w/w.sum(),'valid')
F=[];cutidx=[]
B=[]
for e in EDL:
    a,b,st=e[:3];cutidx.append(len(F));q=list(np.arange(a,b+.5,st));F+=q;B+=[e[3] if len(e)>3 else 1.0]*len(q)
F=np.array(F).round().astype(int);N=len(F);t=np.arange(N)/(N-1)
S=np.interp(t,*zip(*SK));sh-=5
s=np.maximum(np.maximum(np.array(B),1.0095),S/size[F]);s=np.minimum(s,2.05)
MM=np.concatenate([[ (e[4] if len(e)>4 else MG)]*len(np.arange(e[0],e[1]+.5,e[2])) for e in EDL]).astype(float)
def solve(c,D,T0):
    hi=s*sh[F,c];lo=hi+D-s*(D-10);mg=MM if c==0 else 0;hi=hi+mg;lo=lo-mg;T=np.interp(t,*zip(*T0));X=T.copy()
    for _ in range(400):
        X=X+.05*(T-X);X=np.clip(X,lo,hi);e=np.pad(X,2,mode='edge');X=np.convolve(e,[.1,.2,.4,.2,.1],'valid')
    Y=np.clip(X,lo,hi);return Y,Y-X
X,ex=solve(0,1920,XK);Y,ey=solve(1,1080,YK)
print('quadros',N,'dur',round(N*1001/24000,2),'cortes',len(cutidx)-1)
for k,(i,e) in enumerate(zip(cutidx,EDL)):
    j=(cutidx+[N])[k+1]-1
    dj=(X[i]-X[i-1],Y[i]-Y[i-1]) if i else(0,0)
    print(k,e,'t',round(i/23.976,2),'esc',s[i].round(2),s[j].round(2),'tam',(s*size[F])[i].round(),'pos',X[i].round(),Y[i].round(),'salto',np.round(dj))
def fr(j):
    im=cv2.imread(f'f/{F[j]:04d}.jpg') if len(sys.argv)<2 else cv2.imread(f'g/{F[j]:04d}.png')
    im=im[5:-5,5:-5].copy()
    M=np.float32([[s[j],0,X[j]-s[j]*sh[F[j],0]],[0,s[j],Y[j]-s[j]*sh[F[j],1]]])
    o=cv2.warpAffine(im,M,(1920,1080),flags=cv2.INTER_LANCZOS4 if len(sys.argv)>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    if len(sys.argv)>1 and s[j]>1.15:
        a=.35*min(1,s[j]-1);o=cv2.addWeighted(o,1+a,cv2.GaussianBlur(o,(0,0),1.6),-a,0)
    return o
if len(sys.argv)<2:
    W,H=240,135;per=8*14
    im=list(ThreadPoolExecutor(4).map(lambda j:cv2.resize(fr(j),(W,H),interpolation=cv2.INTER_AREA),range(N)))
    for q in range(0,N,per):
        A=np.zeros((14*H,8*W,3),np.uint8)
        for n,j in enumerate(range(q,min(N,q+per))):
            c=im[j].copy();cv2.putText(c,f'{j}:{F[j]}',(3,13),0,.42,(0,0,0),3);cv2.putText(c,f'{j}:{F[j]}',(3,13),0,.42,(255,255,255),1)
            if j in cutidx:cv2.rectangle(c,(0,0),(4,H),(0,0,255),-1)
            A[n//8*H:n//8*H+H,n%8*W:n%8*W+W]=c
        cv2.imwrite(f't{q//per}.jpg',A,[1,85])
else:
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24000/1001','-i','-','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as ex_:
        for o in ex_.map(fr,range(N)): ff.stdin.write(o.tobytes())
    ff.stdin.close();sys.exit(ff.wait())
