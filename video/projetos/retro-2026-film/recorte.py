import sys,numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
from scipy import ndimage as nd
f,o=sys.argv[1:3]
so=ort.SessionOptions();so.intra_op_num_threads=4
s=ort.InferenceSession('mod/birefnet.onnx',so,providers=['CPUExecutionProvider'])
im=Image.open(f).convert('RGB');x=np.asarray(im.resize((1024,1024),Image.BICUBIC),np.float32)/255
x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
y=s.run(None,{s.get_inputs()[0].name:x})[-1][0,0]
if y.min()<0 or y.max()>1: y=1/(1+np.exp(-y))
Image.fromarray((y*255).astype('uint8')).resize(im.size,Image.BICUBIC).save(o)
