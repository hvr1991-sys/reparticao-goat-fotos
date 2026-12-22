import sys,os,numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
s=None
for f in sys.argv[1:]:
    o="cut/"+os.path.basename(f)[:-4]+".png"
    if os.path.exists(o): continue
    s=s or ort.InferenceSession("mod/b.onnx")
    im=Image.open(f).convert("RGB");im.thumbnail((2200,2200))
    x=np.asarray(im.resize((1024,1024),Image.BICUBIC),np.float32)/255
    x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    y=s.run(None,{s.get_inputs()[0].name:x})[-1][0,0]
    if y.min()<0 or y.max()>1: y=1/(1+np.exp(-y))
    a=np.asarray(Image.fromarray((y*255).astype("uint8")).resize(im.size,Image.BICUBIC),np.float32)/255
    a=np.clip((a-.12)/.8,0,1)
    # descontamina a borda: cor do interior propagada para fora
    rgb=np.asarray(im,np.float32);w=(a>.97).astype(np.float32);r=max(4,im.width//250)
    def bl(z):
        for ax in (0,1):
            for _ in range(2):
                c=np.cumsum(np.pad(z,[(r+1,r) if k==ax else (0,0) for k in (0,1)],mode="edge"),axis=ax,dtype=np.float64)
                n=z.shape[ax];z=((np.take(c,np.arange(n)+2*r,ax)-np.take(c,np.arange(n),ax))/(2*r)).astype(np.float32)
        return z
    bw=bl(w);c=np.stack([bl(rgb[...,i]*w)/np.maximum(bw,1e-3) for i in range(3)],-1)
    k=((a<.97)&(bw>.02))[...,None]*(1-a[...,None]);rgb=rgb*(1-k)+c*k
    out=Image.fromarray(np.dstack([rgb,a*255]).clip(0,255).astype("uint8"),"RGBA");out=out.crop(out.getchannel("A").point(lambda v:255*(v>20)).getbbox());out.save(o);print(o,out.size)
