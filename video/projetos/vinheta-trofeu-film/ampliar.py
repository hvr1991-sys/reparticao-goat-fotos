import sys,cv2,numpy as np,onnxruntime as ort,time
_,mod,src,dst=sys.argv
s=ort.InferenceSession(mod); im=cv2.imread(src)[:,:,::-1].astype(np.float32)/255
H,W=im.shape[:2];t=192;p=12;out=np.zeros((H*4,W*4,3),np.float32);t0=time.time()
P=cv2.copyMakeBorder(im,p,p+t,p,p+t,cv2.BORDER_REFLECT_101)
for y in range(0,H,t):
  for x in range(0,W,t):
    q=P[y:y+t+2*p,x:x+t+2*p]
    r=s.run(None,{'x':q.transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[p*4:(p+t)*4,p*4:(p+t)*4]
    a=out[y*4:(y+t)*4,x*4:(x+t)*4];a[:]=r[:a.shape[0],:a.shape[1]]
  print(y,time.time()-t0,flush=True)
cv2.imwrite(dst,(out.clip(0,1)[:,:,::-1]*255+.5).astype(np.uint8))
