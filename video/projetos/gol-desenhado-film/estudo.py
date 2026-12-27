# Estudo do lance: acha as silhuetas quadro a quadro (yolo11m-seg/pose) nos quadros f/NNNN.png; uso: estudo.py a 0 e estudo.py b 0 (só para refazer o gente.pkl)
import sys,torch,cv2,numpy as np,pickle
from ultralytics import YOLO
torch.set_num_threads(4);cv2.setNumThreads(1)
part,w,W=sys.argv[1],0,1
S=YOLO('/tmp/w/yolo11m-seg.pt');P=YOLO('/tmp/w/yolo11m-pose.pt')
idx={'a':list(range(15,101,2)),'b':[*range(167,313,2),*range(325,465,2)]}[part][w::W]
def run(img,x0,y0,k,z,o,ps):
    r=S.predict(img,imgsz=z,conf=.2,classes=[0,32],retina_masks=True,max_det=16,verbose=False)[0]
    h,w=img.shape[:2]
    if r.masks is not None:
        for b,c,p,m in zip(r.boxes.xyxy.numpy(),r.boxes.cls.numpy(),r.boxes.conf.numpy(),r.masks.data.numpy()):
            x1,y1,x2,y2=[int(v) for v in b]; o.append((int(c),float(p),(b/k+[x0,y0,x0,y0]),m[y1:y2+1,x1:x2+1]>0.5,k,(x0,y0,x0+w/k,y0+h/k)))
    r=P.predict(img,imgsz=z,conf=.2,max_det=16,verbose=False)[0]
    for b,kp in zip(r.boxes.xyxy.numpy(),r.keypoints.data.numpy()):
        q=kp.copy();q[:,0]=q[:,0]/k+x0;q[:,1]=q[:,1]/k+y0;ps.append((b/k+[x0,y0,x0,y0],q))
out={}
for n,i in enumerate(idx):
    im=cv2.imread(f'f/{i:04d}.png');o=[];ps=[]
    if part=='a':
        for x0 in (0,320):
            c=im[150:650,x0:x0+400] ; run(cv2.resize(c,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),x0,150,2.0,1024,o,ps)
    else: run(cv2.resize(im,None,fx=4/3,fy=4/3,interpolation=cv2.INTER_CUBIC),0,0,4/3,960,o,ps)
    out[i]=(o,ps)
    if n%5==0: print(n,len(idx),flush=True)
pickle.dump(out,open(f's_{part}{w}.pkl','wb'));print('fim')
