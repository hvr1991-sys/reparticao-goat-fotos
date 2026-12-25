import sys,gc,numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
from scipy import ndimage as nd
o=ort.SessionOptions();o.intra_op_num_threads=4;o.enable_mem_pattern=False;o.enable_cpu_mem_arena=False
S=ort.InferenceSession('birefnet.onnx',o,providers=['CPUExecutionProvider'])
for f in sys.argv[1:]:
    im=Image.open(f'hi/{f}.jpg').convert('RGB');im.thumbnail((2200,2200),Image.LANCZOS)
    a=np.asarray(im.resize((1024,1024),Image.LANCZOS),np.float32)/255;a=((a-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    m=S.run(None,{S.get_inputs()[0].name:a})[-1][0,0];m=1/(1+np.exp(-m));m=(m-m.min())/(np.ptp(m))
    m=np.asarray(Image.fromarray((m*255).astype('uint8')).resize(im.size,Image.LANCZOS),np.float32)/255
    l,n=nd.label(m>.4)
    if n>1:
        z=nd.sum(m>.4,l,range(1,n+1));keep=nd.binary_dilation(np.isin(l,[i+1 for i in range(n) if z[i]>z.max()*.12]),iterations=6);m=m*keep
    m=np.clip((m-.35)/.55,0,1)
    r=np.asarray(im,np.float32);sol=(m>.97);idx=nd.distance_transform_edt(~sol,return_distances=False,return_indices=True)
    r2=r[idx[0],idx[1]];edge=(m<.97)[...,None];r=np.where(edge,r2*.75+r*.25,r)
    q=Image.fromarray(np.dstack([r,m*255]).astype('uint8'),'RGBA');q=q.crop(q.getchannel('A').point(lambda v:255*(v>20)).getbbox());q.save(f'cut/{f}.webp',quality=92);print(f,q.size,flush=True)
