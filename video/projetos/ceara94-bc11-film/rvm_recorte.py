import sys,subprocess,numpy as np,onnxruntime as ort,time
src,a,b,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
W,H=1080,1920
so=ort.SessionOptions(); so.intra_op_num_threads=4
sess=ort.InferenceSession(sys.argv[5] if len(sys.argv) > 5 else 'rvm.onnx',so,providers=['CPUExecutionProvider'])
rd=subprocess.Popen(['ffmpeg','-loglevel','error','-ss',f'{a:.3f}','-i',src,'-t',f'{b-a:.3f}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','0','-crf','22','-row-mt','1','-deadline','good','-cpu-used','4','-auto-alt-ref','0',out],stdin=subprocess.PIPE)
import mediapipe as mp, cv2, os
from mediapipe.tasks.python import vision, BaseOptions
# máscara só de pessoa (cabelo, pele, roupa): tira a cadeira que o RVM às vezes inclui pela metade
MC=os.environ.get('MC_MODEL','/tmp/claude-0/w/mc.tflite')
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=MC),output_confidence_masks=True))
pm_prev=None
def person(f):
    global pm_prev
    ms=[m.numpy_view()[...,0] if m.numpy_view().ndim==3 else m.numpy_view() for m in seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f))).confidence_masks]
    p=np.clip(1-ms[0]-ms[5],0,1)
    p=cv2.GaussianBlur(p,(0,0),6)
    pm_prev=p if pm_prev is None else pm_prev*0.5+p*0.5
    return np.clip((pm_prev-0.4)/0.35,0,1)
rec=[np.zeros([1,1,1,1],np.float32)]*4; ds=np.array([0.25],np.float32)
frames=[]
while True:
    buf=rd.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    frames.append(np.frombuffer(buf,np.uint8).reshape(H,W,3))
def run(f):
    global rec
    x=(f.astype(np.float32)/255).transpose(2,0,1)[None]
    fgr,pha,*rec=sess.run(None,{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':ds})
    return fgr,pha
t0=time.time()
for f in frames[:12]: run(f)        # aquece o estado recorrente
for i,f in enumerate(frames):
    fgr,pha=run(f)
    al=pha[0,0]
    al=np.clip((al-0.04)/0.92,0,1)   # corta névoa de baixa opacidade e fecha o miolo
    # abaixo do queixo (ombros e cadeira): alfa firme, para a cadeira sair sólida e sem véu
    hard=np.clip((al-0.22)/0.3,0,1)
    w=np.clip((np.arange(H)[:,None]-820)/120,0,1)
    al=al*(1-w)+hard*w
    w2=np.clip((np.arange(H)[:,None]-700)/60,0,1)
    al=al*(1-w2)+al*person(f)*w2
    rgb=(fgr[0].transpose(1,2,0)*255).clip(0,255).astype(np.uint8)
    o=np.dstack([rgb,(al*255).astype(np.uint8)])
    wr.stdin.write(o.tobytes())
    if i%30==0: print(i,len(frames),round(time.time()-t0,1),flush=True)
wr.stdin.close(); wr.wait()
