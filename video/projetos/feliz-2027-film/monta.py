"""monta.py <pasta com cut/> <saida> ids... : limpa a borda do recorte e põe o 7 da camisa sempre no mesmo ponto (r7-<id>.webp, 1080x1920).
id:altura:cx:cy:nome gera uma foto de cartaz com outra medida (ex.: 61:300:790:1250:p7-61)"""
import sys,json,glob,os,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
S,O=sys.argv[1:3]; H,CX,CY=230,580,1525  # o 7 da camisa: altura e centro na tela, iguais em todas as fotos
# companheiro que aparece atrás do Cristiano na foto 17: áreas apagadas (pixels do recorte)
TIRA={'61':[[(0,500),(143,500),(143,830),(158,880),(149,910),(140,947),(122,978),(121,997),(113,1030),(106,1090),(72,1157),(60,1217),(0,1260)]],
 '17':[[(341,1060),(358,1103),(366,1163),(372,1208),(392,1263),(424,1309),(400,1335),(384,1353),(371,1463),(373,1603),(370,1663),(362,1723),(370,1783),(355,1946),(440,1948),(415,2010),(300,2010),(200,1723),(200,1403),(232,1313),(257,1243),(277,1173),(302,1168)],
 [(873,1013),(876,1163),(877,1343),(886,1388),(895,1453),(910,1498),(1331,1563),(1331,1013)],
  [(669,591),(690,591),(713,631),(715,636),(695,636),(688,625),(672,620),(669,619)]]}
def trata(k,H=H,CX=CX,CY=CY):
    im=Image.open(f'{S}/cut/{k}.png'); x0,y0,x1,y1=json.load(open(f'{S}/cut/{k}.json')); a=np.asarray(im,np.float32); r,m=a[...,:3],a[...,3]/255
    if k in TIRA:
        t=Image.new('L',im.size,255); [ImageDraw.Draw(t).polygon(p,fill=0) for p in TIRA[k]]; m=m*np.asarray(t.filter(ImageFilter.GaussianBlur(1)),np.float32)/255
    l,n=nd.label(m>.5); z=nd.sum(m>.5,l,range(1,n+1)); c=l[int((y0+y1)/2)-5:int((y0+y1)/2)+5,int((x0+x1)/2)-5:int((x0+x1)/2)+5].max() or int(np.argmax(z))+1
    m=m*nd.binary_dilation(l==c,iterations=5)
    m=np.clip((nd.gaussian_filter(m,.8)-.45)/.5,0,1)
    idx=nd.distance_transform_edt(m<.985,return_distances=False,return_indices=True); e=(m<.985)[...,None]; r=np.where(e,r[idx[0],idx[1]]*.8+r*.2,r)
    s=H/(y1-y0)
    p=np.dstack([r*m[...,None],m*255]); q=Image.fromarray(p.clip(0,255).astype('uint8'),'RGBA')
    q=q.resize((round(q.width*s),round(q.height*s)),Image.LANCZOS); t=Image.new('RGBA',(1080,1920)); t.paste(q,(round(CX-(x0+x1)/2*s),round(CY-(y0+y1)/2*s)))
    b=np.asarray(t,np.float32); al=b[...,3:]; cor=np.where(al>0,b[...,:3]*255/np.maximum(al,1),0).clip(0,255); base=np.where(al[...,0].max(1)>200)[0].max(); print(k,'base',base,'' if base>=1915 else '<< não chega na base')
    b=np.dstack([cor,al]); return Image.fromarray(b.astype('uint8'),'RGBA')
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    ks=sys.argv[3:]
    def f(a):
        k,*m=a.split(':'); t=trata(k,*map(float,m[:3])) if m else trata(k); t.save(f'{O}/{m[3] if m else "r7-"+k}.webp',quality=93,method=4); return t
    with ThreadPoolExecutor(3) as ex: ts=list(ex.map(f,ks))
    W=Image.new('RGB',(len(ks)*360,640))
    for i,t in enumerate(ts):
        b=Image.new('RGBA',(1080,1920),'#efece5'); b.alpha_composite(t); W.paste(b.convert('RGB').resize((356,633)),(i*360,0))
    W.save(f'{S}/prova.jpg',quality=90)
