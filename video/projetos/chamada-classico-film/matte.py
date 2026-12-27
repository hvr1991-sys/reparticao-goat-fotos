# matte.py nome entrada ini dur fps largura  -> mt/nome.npy (alpha uint8 T,H,W) ; imagem: dur=0
import sys,numpy as np,onnxruntime as ort,subprocess,cv2
n,src,a,d,fps,W=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
if d==0:
    im=cv2.cvtColor(cv2.imread(src),cv2.COLOR_BGR2RGB);im=cv2.resize(im,(W,round(im.shape[0]*W/im.shape[1])),interpolation=cv2.INTER_AREA);F=[im]*8
else:
    p=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().split(',');H=round(int(p[1])*W/int(p[0])/2)*2
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(d),'-i',src,'-vf',f'fps={fps},scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    F=np.frombuffer(r,np.uint8).reshape(-1,H,W,3)
o=ort.SessionOptions();o.intra_op_num_threads=2;s=ort.InferenceSession((sys.argv[7] if len(sys.argv) > 7 else 'm/rvm.onnx'),o,providers=['CPUExecutionProvider'])
rec=[np.zeros((1,1,1,1),np.float32)]*4;ds=np.array([min(1,512/max(F[0].shape[:2]))],np.float32);out=[]
for f in F:
    fg,pha,*rec=s.run(None,{'src':(f.astype(np.float32)/255).transpose(2,0,1)[None],**{f'r{i+1}i':rec[i] for i in range(4)},'downsample_ratio':ds});out.append((pha[0,0]*255).astype(np.uint8))
out=np.array(out if d else out[-1:]);np.save(f'mt/{n}.npy',out);print(n,out.shape)
k=np.linspace(0,len(out)-1,6).astype(int);cv2.imwrite(f'mt/{n}.jpg',cv2.resize(np.hstack([(F[i][...,::-1]*(out[i][...,None]/255.)+np.array([200,0,200])*(1-out[i][...,None]/255.)).astype(np.uint8) for i in (k if d else [0])]),None,fx=.4,fy=.4))
