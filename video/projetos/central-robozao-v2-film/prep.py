from PIL import Image,ImageFilter,ImageEnhance,ImageOps
import numpy as np
from multiprocessing import Pool
def trim(im): return im.crop(im.getchannel("A").point(lambda v:255 if v>20 else 0).getbbox())
def lim(im,h=1400):
    k=min(1,h/im.height,1800/im.width); return im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
def alfa(im):   # tira sombra solta e fecha a borda
    a=np.asarray(im.getchannel("A")).astype(float); a=np.clip((a-110)/110,0,1)*255; im=im.copy(); im.putalpha(Image.fromarray(a.astype("uint8"))); return im
def meio(im,cel,fg,bg,contraste=1.3,ang=.6):
    """retícula: ponto cresce com a sombra"""
    g=ImageOps.autocontrast(im.convert("L"),cutoff=1); g=ImageEnhance.Contrast(g).enhance(contraste); l=np.asarray(g).astype(float)/255; h,w=l.shape
    y,x=np.mgrid[0:h,0:w]; u=(x*np.cos(ang)+y*np.sin(ang))*np.pi/cel; v=(-x*np.sin(ang)+y*np.cos(ang))*np.pi/cel
    s=(np.cos(u)*np.cos(v)+1)/2; m=np.clip((s-(l*1.05-.02))*cel*.55+.5,0,1)[...,None]
    o=np.array(bg)*(1-m)+np.array(fg)*m; return Image.fromarray(o.astype("uint8"),"RGB")
P,Y,B=(11,11,11),(255,212,0),(255,255,255)
def corte(a):
    n,arq,box=a; im=Image.open("img/"+arq).convert("RGBA"); im=im.crop(box) if box else im; im=lim(trim(alfa(im)))
    A=im.getchannel("A"); rgb=ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(1.08)).enhance(1.12).filter(ImageFilter.UnsharpMask(2,70,2)); c=rgb.convert("RGBA"); c.putalpha(A); c.save(f"a/{n}.png")
    cel=max(6,im.height/150)
    for s,f,b in(("p",P,B),("y",P,Y)): h=meio(im,cel,f,b).convert("RGBA"); h.putalpha(A); h.save(f"a/{n}-{s}.png")
    m=24; g=Image.new("L",(im.width+2*m,im.height+2*m)); g.paste(A,(m,m)); d=g.filter(ImageFilter.GaussianBlur(7)).point(lambda v:255 if v>22 else 0).filter(ImageFilter.GaussianBlur(1.2)); s=Image.new("RGBA",g.size,(255,255,255,0)); s.putalpha(d); s.save(f"a/{n}-s.png"); print(n,im.size)
def foto(a):
    n,arq,box,cel=a; im=Image.open("img/"+arq).convert("RGB").crop(box); k=1500/im.width; im=im.resize((1500,round(im.height*k)),Image.LANCZOS); im.save(f"a/{n}.jpg",quality=92); meio(im,cel,P,Y).save(f"a/{n}-y.jpg",quality=92); meio(im,cel,P,B).save(f"a/{n}-p.jpg",quality=92); print(n,im.size)
if __name__=="__main__":
    with Pool(4) as p:
        r=p.map_async(corte,[("heroi","heroi.png",None),("lingua","md-cr7lingua.webp",None),("cr7a","cr7-a.png",None),("cr7c","cr7-c.png",None),("cr7b","cr7-b.png",None)],1); q=p.map_async(foto,[("olho","f4.png",(330,250,760,592),13),("rosto","f4.png",(20,20,880,1300),12),("f1","f1.png",(30,90,1570,780),11),("f2","f2.png",(30,20,1570,780),11)],1); r.get(); q.get()
