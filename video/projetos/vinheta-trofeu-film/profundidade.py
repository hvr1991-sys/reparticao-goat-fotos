import sys,cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=4
s=ort.InferenceSession(sys.argv[1],o);im=cv2.imread('crop4.png')[:,:,::-1]
x=cv2.resize(im,(700,742),interpolation=cv2.INTER_AREA).astype(np.float32)/255
x=(x-[.485,.456,.406])/[.229,.224,.225]
i=s.get_inputs()[0].name
d=s.run(None,{i:x.astype(np.float32).transpose(2,0,1)[None]})[0].squeeze()
d=(d-d.min())/(d.max()-d.min());np.save('depth.npy',d);print(d.shape)
g=cv2.applyColorMap((d*255).astype(np.uint8),cv2.COLORMAP_INFERNO)
a=cv2.resize(im[:,:,::-1],(700,742),interpolation=cv2.INTER_AREA)
cv2.imwrite('v1.jpg',np.hstack([a,g]))
cv2.imwrite('v2.jpg',np.vstack([im[600:1300,900:2000,::-1],im[1780:2280,400:1500,::-1]]))
