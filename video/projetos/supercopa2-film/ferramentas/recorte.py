"""Matte do jogador (RobustVideoMatting, rvm/rvm.onnx na pasta atual).
Uso: python3 recorte.py <video> <início em s: (quadro-0,5)/30> <nº quadros> <pasta> <downsample>"""
import subprocess,sys,numpy as np,onnxruntime as ort
from PIL import Image
B,t0,n,o,ratio=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4],float(sys.argv[5])
s=ort.InferenceSession('rvm/rvm.onnx',providers=['CPUExecutionProvider'])
raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-i',B,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,1920,1080,3);print(len(fr))
r=[np.zeros((1,1,1,1),'f4')]*4
seq=[0]*6+list(range(len(fr)))   # aquece a memória com o 1º quadro
import os;os.makedirs(o,exist_ok=True)
for k,i in enumerate(seq):
    x=fr[i].astype('f4').transpose(2,0,1)[None]/255
    f,p,*r=s.run(None,dict(src=x,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([ratio],'f4')))
    if k>=6: np.save(f'{o}/{i:03d}.npy',(p[0,0]*255).astype(np.uint8)); 
    if k>=6 and (k-6)%6==0: Image.fromarray(np.concatenate([(f[0].transpose(1,2,0)*p[0,0][...,None]+(1-p[0,0][...,None])*np.array([1,0,1]))],1).clip(0,1).__mul__(255).astype(np.uint8)).resize((250,444)).save(f'{o}/v{i:03d}.png')
