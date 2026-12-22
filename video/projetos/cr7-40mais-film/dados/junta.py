import subprocess,json
gap=[.18,.3,.45,.4,.45,.35,.4,.3,.55,0]
t=.25;out=[];inp=[];fl=[]
for i in range(10):
    f=f"voz/Fenrir-{i}.wav";d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
    out.append([round(t,3),round(t+d,3)]);inp+=["-i",f];fl.append(f"[{i}]afade=t=in:d=0.01,areverse,afade=t=in:d=0.03,areverse,adelay={int(t*1000)}[a{i}]");t+=d+gap[i]
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(fl)+";"+"".join(f"[a{i}]" for i in range(10))+"amix=10:normalize=0,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,loudnorm=I=-15:TP=-1.5,aresample=48000","voz/narracao.wav"],check=True)
json.dump(out,open("voz/falas.json","w"));print(out)
