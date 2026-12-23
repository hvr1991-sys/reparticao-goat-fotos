"""Recorte fino: BiRefNet-portrait no quadro todo + segunda passada em janelas (borda em alta), só pessoa principal, cor da borda descontaminada."""
import sys,numpy as np,onnxruntime as ort
from PIL import Image
from scipy import ndimage as nd
o=ort.SessionOptions();o.intra_op_num_threads=4;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
s=ort.InferenceSession("mod/b.onnx",o);s2=ort.InferenceSession("mod/lite.onnx",o);nm=s.get_inputs()[0].name
def seg(im,s=s):
    x=np.asarray(im.resize((1024,1024),Image.BICUBIC),np.float32)/255
    y=s.run(None,{nm:((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)})[-1][0,0]
    if y.min()<0 or y.max()>1:y=1/(1+np.exp(-y))
    return np.asarray(Image.fromarray(y.astype(np.float32)).resize(im.size,Image.BICUBIC)).clip(0,1)
for n in sys.argv[1:]:
    im=Image.open(f'up/{n}.png').convert('RGB');W,H=im.size;a0=seg(im)
    # janelas ~55% com sobreposição
    w,h=int(W*.62),int(H*.55);acc=np.zeros((H,W));pe=np.zeros((H,W))
    if max(W,H)>1300:
        for x in (0,W-w):
            for y in (0,H-h):
                t=seg(im.crop((x,y,x+w,y+h)),s2)
                k=np.outer(np.hanning(h+2)[1:-1],np.hanning(w+2)[1:-1])+1e-4
                acc[y:y+h,x:x+w]+=t*k;pe[y:y+h,x:x+w]+=k
        t=acc/pe
        # a janela só decide na faixa da borda; dentro e fora valem a 1ª passada
        r=max(6,W//110);ins=nd.binary_erosion(a0>.9,iterations=r);out=~nd.binary_dilation(a0>.1,iterations=r)
        a=np.where(ins,1,np.where(out,0,t*.65+a0*.35))
    else:a=a0
    lb,k=nd.label(a>.4);
    if k>1:
        sz=nd.sum(a>.4,lb,range(1,k+1));m=nd.binary_dilation(lb==1+int(np.argmax(sz)),iterations=5);a=a*m
    a=np.clip((a-.15)/.75,0,1);a=nd.gaussian_filter(a,.7);a=np.clip((a-.08)/.9,0,1)
    rgb=np.asarray(im,np.float32);sol=nd.binary_erosion(a>.97,iterations=3);sg=max(3,W/400)
    bw=nd.gaussian_filter(sol.astype(np.float32),sg);c=np.stack([nd.gaussian_filter(rgb[...,i]*sol,sg)/np.maximum(bw,1e-3) for i in range(3)],-1)
    ix=nd.distance_transform_edt(~sol,return_distances=False,return_indices=True);nn=rgb[tuple(ix)];c=np.where(bw[...,None]>.02,c,nn)
    k=np.clip((.99-a)/.6,0,1)[...,None];rgb=rgb*(1-k)+c*k
    q=Image.fromarray(np.dstack([rgb,a*255]).clip(0,255).astype('uint8'),'RGBA');q=q.crop(Image.fromarray(((a>.08)*255).astype('uint8')).getbbox());q.save(f'cut/{n}.png');print(n,q.size,flush=True)
