import subprocess, numpy as np, json, sys
W,H=720,1280; fps=10
p=subprocess.run(["ffmpeg","-v","error","-i","dl/bruto.mp4","-vf",f"fps={fps}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
n=len(p)//(W*H*3); fr=np.frombuffer(p,np.uint8)[:n*W*H*3].reshape(n,H,W,3)
out=[]
for i in range(n):
    a=fr[i,820:1060].astype(int)
    wh=(a.min(2)>225)
    d0=(a.max(2)<70); dk=d0.copy()
    for dy in range(-2,3):
        for dx in range(-2,3): dk|=np.roll(np.roll(d0,dy,0),dx,1)
    m=wh&dk
    rows=m.sum(1)
    ys=np.where(rows>=4)[0]
    if len(ys)<6: out.append(None); continue
    cols=np.where(m[ys.min():ys.max()+1].sum(0)>0)[0]
    out.append([int(cols.min()),int(ys.min()+820),int(cols.max()),int(ys.max()+820),int(m.sum())])
json.dump(out,open("det.json","w"))
for i,o in enumerate(out): print(f"{i/fps:5.1f}",o)
