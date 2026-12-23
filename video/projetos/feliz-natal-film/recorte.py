"""Recorte do apresentador (RobustVideoMatting). Uso: python3 recorte.py bruto.mp4 rvm_resnet50_fp32.onnx  -> pha/NNNN.png"""
import sys,cv2,numpy as np,onnxruntime as ort,time,os
s=ort.InferenceSession(sys.argv[2],providers=['CPUExecutionProvider'])
c=cv2.VideoCapture(sys.argv[1]);os.makedirs('pha',exist_ok=True)
r=[np.zeros((1,1,1,1),np.float32)]*4; d=np.array([0.3],np.float32); n=0;t=time.time()
fr=[]
def run(f,save):
    global r
    x=cv2.cvtColor(f,cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2,0,1)[None]/255
    o=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':d})
    r=o[2:]
    if save is not None: cv2.imwrite(f'pha/{save:04d}.png',(o[1][0,0]*255).astype(np.uint8))
first=True
while 1:
    ok,f=c.read()
    if not ok:break
    if first:
        for _ in range(8): run(f,None)
        first=False
    run(f,n); n+=1
    if n%20==0: print(n,time.time()-t,flush=True)
print('fim',n)
