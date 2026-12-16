import sys,subprocess,numpy as np,onnxruntime as ort,time
src,a,b,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
W,H=1080,1920
so=ort.SessionOptions(); so.intra_op_num_threads=4
sess=ort.InferenceSession(sys.argv[5] if len(sys.argv) > 5 else 'rvm.onnx',so,providers=['CPUExecutionProvider'])
rd=subprocess.Popen(['ffmpeg','-loglevel','error','-ss',f'{a:.3f}','-i',src,'-t',f'{b-a:.3f}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','0','-crf','22','-row-mt','1','-deadline','good','-cpu-used','4','-auto-alt-ref','0',out],stdin=subprocess.PIPE)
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
    rgb=(fgr[0].transpose(1,2,0)*255).clip(0,255).astype(np.uint8)
    o=np.dstack([rgb,(al*255).astype(np.uint8)])
    wr.stdin.write(o.tobytes())
    if i%30==0: print(i,len(frames),round(time.time()-t0,1),flush=True)
wr.stdin.close(); wr.wait()
