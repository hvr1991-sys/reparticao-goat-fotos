import sys,time,cv2,numpy as np,onnxruntime as o
model,out=sys.argv[1:3];fr=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else range(71)
P=np.load('pos.npz');s=o.InferenceSession(model,providers=['CPUExecutionProvider']);import os;os.makedirs(out,exist_ok=True)
for j in fr:
    if os.path.exists(f'{out}/{j:03d}.png'):continue
    t0=time.time();im=cv2.imread(f'base/{j:03d}.png');h,w=im.shape[:2];x,y,T=P['X'][j],P['Y'][j],P['T'][j]
    R=960 if j<4 else int(np.clip(T*1.95,460,620))                       # meia largura do recorte em volta dele
    cx=x;x0=int(np.clip(cx-R,0,w-2*R));x1=min(w,x0+2*R)
    c=im[:,x0:x1];i=cv2.resize(c,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.
    i=((i-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4')
    m=s.run(None,{'input_image' if s.get_inputs()[0].name=='input_image' else s.get_inputs()[0].name:i})[-1][0,0]
    if m.min()<-.01 or m.max()>1.01:m=1/(1+np.exp(-m))
    M=np.zeros((h,w),np.uint8);M[:,x0:x1]=(cv2.resize(m,(x1-x0,h),interpolation=cv2.INTER_CUBIC).clip(0,1)*255)
    cv2.imwrite(f'{out}/{j:03d}.png',M);print(j,round(time.time()-t0,1),flush=True)
