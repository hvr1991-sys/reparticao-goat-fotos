import mediapipe as mp,cv2,sys,json,numpy as np
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
K={0:[(0,140,100),(16,140,100)],17:[(17,130,95),(20,110,95),(24,80,110),(27,75,110),(30,85,110),(36,85,95)],37:[(37,110,80),(43,105,85),(49,105,100),(51,115,110)],
52:[(52,70,100),(55,85,90),(58,105,85),(60,110,60),(63,110,65),(67,110,75),(70,115,90),(87,115,90)],88:[(88,145,75),(96,155,95),(104,165,90),(123,160,90)],
124:[(124,155,80),(133,155,95),(142,155,115),(157,160,110)],158:[(158,110,90),(168,125,75),(178,110,100),(188,105,85)],189:[(189,120,100),(195,125,80),(205,135,75),(213,150,90),(220,165,95),(231,160,100)],
232:[(232,125,90),(240,145,85),(247,125,95),(253,110,115),(260,110,115)],261:[(261,165,110),(270,180,90),(301,165,85)],302:[(302,110,90),(310,170,100),(318,190,100),(325,190,80),(336,150,90),(341,150,110),(350,120,110),(355,120,100)],
356:[(356,130,80),(370,115,75),(380,120,80),(403,130,90)],404:[(404,110,90),(412,120,75),(418,170,75),(424,200,95),(428,215,115),(436,205,115),(447,165,100)],448:[(448,120,110),(457,125,110),(465,155,110),(475,165,90),(503,165,95),(515,180,100),(525,170,115),(547,170,110)]}
ss=sorted(K)
def roi(i):
    s=[x for x in ss if x<=i][-1];k=np.array(K[s],float);return np.interp(i,k[:,0],k[:,1])*7.16,np.interp(i,k[:,0],k[:,2])*7.16,s
o=V.PoseLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='pose_heavy.task'),num_poses=2,min_pose_detection_confidence=.2,min_pose_presence_confidence=.2)
d=V.PoseLandmarker.create_from_options(o);out={}
for i in range(int(sys.argv[1]),548,4):
    cx,cy,s=roi(i);im=cv2.imread(f'f/{i:04d}.jpg');im=cv2.copyMakeBorder(im,200,200,200,200,cv2.BORDER_REPLICATE)
    big=s in(261,302,448,404);best=None
    for R in ([560,460,650] if big else [420,520,340]):
        x0=int(np.clip(cx+200-R,0,2320-2*R));y0=int(np.clip(cy+200-R,0,max(0,1480-2*R)));c=im[y0:y0+2*R,x0:x0+2*R]
        r=d.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(c[:,:,::-1])))
        for L in r.pose_landmarks:
            q=np.array([[p.x*c.shape[1]+x0-200,p.y*c.shape[0]+y0-200,p.visibility] for p in L])
            sh=(q[11]+q[12])/2;hp=(q[23]+q[24])/2;m=(sh+hp)/2
            t=np.hypot(*(sh-hp)[:2]);sc=abs(m[0]-cx)+.5*abs(m[1]-cy)-.3*t
            if best is None or sc<best[0]: best=(sc,q)
        if best is not None and best[0]<80: break
    out[i]=best[1].round(1).tolist() if best else None
json.dump(out,open(f'q{sys.argv[1]}.json','w'))
