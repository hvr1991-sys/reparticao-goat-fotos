import sys,numpy as np,onnxruntime as ort
from PIL import Image
o=ort.SessionOptions();o.intra_op_num_threads=4
s=ort.InferenceSession("mod/up4.onnx",o);print([(i.name,i.shape,i.type) for i in s.get_inputs()])
BOX={'chute':(180,100,720,600),'comemora':(330,360,960,2040),'costas':(180,680,980,1620),'aquece':(60,0,682,853)}
def up(a,T=224,p=16):
    h,w,_=a.shape;out=np.zeros((h*4,w*4,3),np.float32);A=np.pad(a,((p,p+T),(p,p+T),(0,0)),mode='reflect' if min(h,w)>T+p else 'edge')
    for y in range(0,h,T):
        for x in range(0,w,T):
            t=A[y:y+T+2*p,x:x+T+2*p].transpose(2,0,1)[None]
            r=s.run(None,{s.get_inputs()[0].name:t.astype(np.float32)})[0][0].transpose(1,2,0)[p*4:-p*4,p*4:-p*4]
            hh,ww=min(T,h-y)*4,min(T,w-x)*4;out[y*4:y*4+hh,x*4:x*4+ww]=r[:hh,:ww]
    return out
for n in sys.argv[1:]:
    f=f'src/{n}.png' if n.startswith('est') else f'src/{n}.jpg'
    im=Image.open(f);al=None
    if im.mode=='RGBA':
        al=im.getchannel('A');b=np.asarray(im,np.float32)[...,:3]
        # preenche fora do recorte com a cor da borda para a ampliação não puxar preto
        from scipy import ndimage as nd
        ix=nd.distance_transform_edt(np.asarray(al)<245,return_distances=False,return_indices=True);im=Image.fromarray(b[tuple(ix)].astype('uint8'))
    im=im.convert('RGB')
    if n in BOX: im=im.crop(BOX[n])
    a=np.asarray(im,np.float32)/255;r=up(a).clip(0,1)
    z=np.asarray(im.resize((im.width*4,im.height*4),Image.LANCZOS),np.float32)/255
    r=Image.fromarray(((.7*r+.3*z)*255).clip(0,255).astype('uint8'))   # mistura com o original para manter o rosto fiel
    k=min(1,2600/max(r.size));r=r.resize((round(r.width*k),round(r.height*k)),Image.LANCZOS)
    r.save(f'up/{n}.png');
    if al: al.resize(r.size,Image.LANCZOS).save(f'up/{n}-a.png')
    print(n,im.size,r.size,flush=True)
