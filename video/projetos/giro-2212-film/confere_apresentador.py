import sys,subprocess,numpy as np
U=sys.argv[1]
def a(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","8000","-f","f32le","-"],capture_output=True).stdout,np.float32)
for k in sys.argv[2:]:
    f=f"assets/apresentador/{k}.webm"; x,y=a(f),a(f"{U}/c-{k}.mp3"); n=len(x)+len(y)
    c=np.fft.irfft(np.fft.rfft(x,2*n)*np.conj(np.fft.rfft(y,2*n))); i=int(np.argmax(c)); i=i-2*n if i>n else i
    d=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size","-of","csv=p=0",f],capture_output=True,text=True).stdout.strip()
    print(k,"atraso do áudio (ms):",round(i/8,1),"dur,tam",d)
    subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i","color=0xFFD318:s=1088x1920:r=25","-c:v","libvpx-vp9","-i",f,"-filter_complex","[0][1]overlay=shortest=1,fps=2,scale=300:-1,tile=8x1","-frames:v","1",f"{U}/v-{k}.jpg"])
