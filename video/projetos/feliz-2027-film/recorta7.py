"""recorta7.py <pasta com hi/, cut/ e birefnet.onnx> <pasta do projeto> ids... : recorte BiRefNet de cada Cristiano em cut/"""
import sys,json,os,numpy as np,onnxruntime as ort
from PIL import Image
from scipy import ndimage as nd
S,P=sys.argv[1:3]; sete=json.load(open(P+'/sete.json'))
o=ort.SessionOptions();o.intra_op_num_threads=4;o.enable_mem_pattern=False;o.enable_cpu_mem_arena=False
M=ort.InferenceSession(S+'/birefnet.onnx',o,providers=['CPUExecutionProvider'])
# recorte em alturas do 7 a partir do centro dele: esquerda, direita, cima, baixo
C={'17':(1.75,2.35,3.2,3.3),'61':(1.75,1.7,2.9,3.6),'53':(2.6,1.7,2.9,2),'28':(1.6,2.0,3.2,6.2),'10':(1.9,2.5,2.2,2),'16':(1.4,2.2,3.6,3),'24':(2.6,4.6,3,4.5),'35':(1.2,2.7,2.6,2.6),'52':(2.0,1.1,3,5.6),
 '29':(1.5,1.7,2.8,3.2),'48':(1.3,1.3,2.4,4),'38':(3.4,3.9,2.6,6),'1':(1.6,1.3,2.2,2),
 'n1':(4.2,4.2,2.3,6.4),'n2':(1.9,2.4,2.2,6.2),'n3':(2.8,4.4,2.6,6.5),'n6':(1.96,4.8,2.1,7.8),'n7':(1.5,2.1,2.8,1.75),'n9':(.8,2.5,2.9,1.85),'n11':(2.6,1.8,2.5,5.2),'n13':(1.4,2.2,2.8,2.5),'n14':(1.9,2.7,2.1,5.4)}
for k in sys.argv[3:]:
    im=Image.open(f"{S}/{sete[k]['f']}").convert('RGB'); x0,y0,x1,y1=sete[k]['b']; h=y1-y0; cx,cy=(x0+x1)/2,(y0+y1)/2; l,r,t,b=C[k]
    q=[int(max(0,cx-l*h)),int(max(0,cy-t*h)),int(min(im.width,cx+r*h)),int(min(im.height,cy+b*h))]; im=im.crop(q)
    a=np.asarray(im.resize((1024,1024),Image.LANCZOS),np.float32)/255;a=((a-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    m=M.run(None,{M.get_inputs()[0].name:a})[-1][0,0]; m=1/(1+np.exp(-m)) if m.min()<-.01 or m.max()>1.01 else m
    m=np.asarray(Image.fromarray((np.clip(m,0,1)*255).astype('uint8')).resize(im.size,Image.LANCZOS))
    im.putalpha(Image.fromarray(m)); im.save(f'{S}/cut/{k}.png',compress_level=1); json.dump([(x0-q[0]),(y0-q[1]),(x1-q[0]),(y1-q[1])],open(f'{S}/cut/{k}.json','w')); print(k,im.size,flush=True)
