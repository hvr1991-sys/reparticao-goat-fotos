# tira do recorte o que nao e o atleta: pedacos soltos + poligonos marcados a mao
import cv2,numpy as np,os
P=np.load('pos.npz');os.makedirs('mf',exist_ok=True)
FORA,DENTRO={},{}
if os.path.exists('retoque.py'):exec(open('retoque.py').read())
for j in range(71):
    m=cv2.imread(f'ml/{j:03d}.png',0)
    for sinal,D in((0,FORA),(1,DENTRO)):
        for pol in D.get(j,[]):
            z=np.zeros_like(m);cv2.fillPoly(z,[np.array(pol,np.int32)],255);z=cv2.GaussianBlur(z,(0,0),2)
            m=np.maximum(m,z) if sinal else (m*(1-z/255.)).astype('u1')
    n,l,st,_=cv2.connectedComponentsWithStats((m>70).astype('u1'));k=1+np.argmax(st[1:,4])
    v=cv2.dilate((l==k).astype('u1'),np.ones((15,15)));cv2.imwrite(f'mf/{j:03d}.png',m*v)
