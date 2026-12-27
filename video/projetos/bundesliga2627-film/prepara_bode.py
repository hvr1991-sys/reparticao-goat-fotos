"""Bodinho: recorte (BiRefNet, PNG com alfa, virado para a direita) -> camada em duotone 1331 px. Uso: python3 prepara_bode.py bode.png"""
import sys,cv2,numpy as np
from prepara import duo,aperta,sv,PB
r=cv2.imread(sys.argv[1],cv2.IMREAD_UNCHANGED); m=np.zeros(r.shape[:2],np.uint8)
cv2.fillPoly(m,[np.array([(646,150),(775,150),(775,335),(733,352),(716,322),(694,305),(668,297),(650,296)])],255) # terceiro chifre, atrás da testa
r[:,:,3]=(r[:,:,3]*(1-cv2.GaussianBlur(m,(0,0),1.2)/255.)).astype(np.uint8)
r=cv2.resize(aperta(r),(1331,1341),interpolation=cv2.INTER_LANCZOS4)
b=cv2.addWeighted(r[:,:,:3],1.5,cv2.GaussianBlur(r[:,:,:3],(0,0),2.5),-.5,0); r=np.dstack([b,r[:,:,3]])
sv('bode',duo(r,PB,gam=.8,clahe=3))
