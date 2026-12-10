import subprocess,json
S=[(0.10,5.62),(6.22,7.30),(7.78,9.48),(10.48,11.24),(11.66,16.86),(17.10,17.84),(18.82,19.56),(20.94,23.70),(24.16,27.40),(28.06,36.90)]
D=0.12
src="brutos/sdr.mp4"  # bruto IMG_0282.MOV convertido HLG->SDR BT.709 (zscale+tonemap hable); out="assets/presenter.mp4"
f=[]
for i,(a,b) in enumerate(S):
    f.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,format=yuv420p[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS[a{i}]")
v="v0";a="a0";L=S[0][1]-S[0][0]
for i in range(1,len(S)):
    f.append(f"[{v}][v{i}]xfade=transition=fade:duration={D}:offset={L-D:.3f}[xv{i}];[{a}][a{i}]acrossfade=d={D}:c1=tri:c2=tri[xa{i}]")
    v=f"xv{i}";a=f"xa{i}";L+=S[i][1]-S[i][0]-D
f.append(f"[{a}]afade=t=in:d=0.05,afade=t=out:st={L-0.15:.3f}:d=0.15[ao]")
subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-filter_complex",";".join(f),"-map",f"[{v}]","-map","[ao]","-c:v","libx264","-crf","14","-preset","fast","-c:a","aac","-b:a","256k",out],check=True)
# map
starts=[];o=0
for i,(a,b) in enumerate(S):
    starts.append(o); o+=b-a-D
json.dump({"S":S,"D":D,"starts":starts,"dur":L},open("brutos/map.json","w"))
print("dur",L, "joins",[round(s,2) for s in starts[1:]])
